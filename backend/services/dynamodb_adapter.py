"""AWS DynamoDB storage repository implementation using boto3 and TransactWriteItems."""

from __future__ import annotations

import base64
import json
import os
from decimal import Decimal
from typing import Any

import boto3
from boto3.dynamodb.conditions import Attr, Key
from botocore.exceptions import ClientError

from backend.services.storage_base import StorageRepository
from backend.utils.errors import ConflictError, NotFoundError


def _to_ddb(obj: Any) -> Any:
    """Convert Python floats into Decimals for DynamoDB compatibility."""
    if isinstance(obj, float):
        return Decimal(str(obj))
    if isinstance(obj, dict):
        return {k: _to_ddb(v) for k, v in obj.items() if v is not None}
    if isinstance(obj, list):
        return [_to_ddb(v) for v in obj]
    return obj


def _from_ddb(obj: Any) -> Any:
    """Convert DynamoDB Decimals back into standard Python ints/floats."""
    if isinstance(obj, Decimal):
        return int(obj) if obj % 1 == 0 else float(obj)
    if isinstance(obj, dict):
        return {k: _from_ddb(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_from_ddb(v) for v in obj]
    return obj


def _encode_cursor(key: dict[str, Any] | None) -> str | None:
    if not key:
        return None
    raw = json.dumps(_from_ddb(key)).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii")


def _decode_cursor(cursor: str | None) -> dict[str, Any] | None:
    if not cursor:
        return None
    try:
        raw = base64.urlsafe_b64decode(cursor.encode("ascii")).decode("utf-8")
        return json.loads(raw)
    except Exception:
        return None


class DynamoDBRepository(StorageRepository):
    """Production AWS DynamoDB backend with GSI queries and atomic conditional transactions."""

    def __init__(self, region: str, table_prefix: str, endpoint_url: str | None = None):
        self.region = region
        self.prefix = table_prefix
        self.endpoint_url = endpoint_url
        boto_kwargs: dict[str, Any] = {"region_name": region}
        if endpoint_url:
            boto_kwargs["endpoint_url"] = endpoint_url
            boto_kwargs.setdefault("aws_access_key_id", os.getenv("AWS_ACCESS_KEY_ID", "test"))
            boto_kwargs.setdefault("aws_secret_access_key", os.getenv("AWS_SECRET_ACCESS_KEY", "test"))
        self.ddb = boto3.resource("dynamodb", **boto_kwargs)
        self.client = boto3.client("dynamodb", **boto_kwargs)

        self.users_table = self.ddb.Table(f"{table_prefix}-users")
        self.donations_table = self.ddb.Table(f"{table_prefix}-donations")
        self.requests_table = self.ddb.Table(f"{table_prefix}-requests")
        self.matches_table = self.ddb.Table(f"{table_prefix}-matches")
        self.assignments_table = self.ddb.Table(f"{table_prefix}-assignments")
        self.notifications_table = self.ddb.Table(f"{table_prefix}-notifications")
        self.audit_table = self.ddb.Table(f"{table_prefix}-audit-logs")
        self.contact_table = self.ddb.Table(f"{table_prefix}-contact-messages")

    def _table_name(self, suffix: str) -> str:
        return f"{self.prefix}-{suffix}"

    @staticmethod
    def _update_item(table: Any, key: dict[str, str], updates: dict[str, Any]) -> dict[str, Any]:
        clean = {k: _to_ddb(v) for k, v in updates.items() if v is not None}
        if not clean:
            resp = table.get_item(Key=key)
            item = resp.get("Item")
            if not item:
                raise NotFoundError("Item not found")
            return _from_ddb(item)
        expr_names = {f"#k_{i}": k for i, k in enumerate(clean.keys())}
        expr_vals = {f":v_{i}": v for i, v in enumerate(clean.values())}
        set_clause = ", ".join(f"#k_{i} = :v_{i}" for i in range(len(clean)))
        first_key = next(iter(key.keys()))
        try:
            resp = table.update_item(
                Key=key,
                UpdateExpression=f"SET {set_clause}",
                ExpressionAttributeNames=expr_names,
                ExpressionAttributeValues=expr_vals,
                ConditionExpression=Attr(first_key).exists(),
                ReturnValues="ALL_NEW",
            )
            return _from_ddb(resp["Attributes"])
        except ClientError as exc:
            if exc.response["Error"]["Code"] == "ConditionalCheckFailedException":
                raise NotFoundError("Record not found") from exc
            raise

    @staticmethod
    def _scan_paginated(
        table: Any,
        filter_expr: Any = None,
        limit: int = 20,
        cursor: str | None = None,
        sort_key: str = "created_at",
    ) -> dict[str, Any]:
        kwargs: dict[str, Any] = {"Limit": max(limit, 50)}
        if filter_expr is not None:
            kwargs["FilterExpression"] = filter_expr
        start_key = _decode_cursor(cursor)
        if start_key:
            kwargs["ExclusiveStartKey"] = start_key
        resp = table.scan(**kwargs)
        items = [_from_ddb(it) for it in resp.get("Items", [])]
        items.sort(key=lambda x: str(x.get(sort_key, "")), reverse=True)
        return {
            "items": items[:limit],
            "next_cursor": _encode_cursor(resp.get("LastEvaluatedKey")),
            "total": len(items),
        }

    # --- Users ---
    def create_user(self, user: dict[str, Any]) -> dict[str, Any]:
        existing = self.get_user_by_email(user["email"])
        if existing:
            raise ConflictError("An account with this email already exists")
        item = _to_ddb({**user, "email": user["email"].lower()})
        self.users_table.put_item(Item=item, ConditionExpression=Attr("user_id").not_exists())
        return _from_ddb(item)

    def get_user_by_id(self, user_id: str) -> dict[str, Any] | None:
        resp = self.users_table.get_item(Key={"user_id": user_id})
        item = resp.get("Item")
        return _from_ddb(item) if item else None

    def get_user_by_email(self, email: str) -> dict[str, Any] | None:
        resp = self.users_table.query(
            IndexName="email-index",
            KeyConditionExpression=Key("email").eq(email.strip().lower()),
            Limit=1,
        )
        items = resp.get("Items", [])
        return _from_ddb(items[0]) if items else None

    def update_user(self, user_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        return self._update_item(self.users_table, {"user_id": user_id}, updates)

    def list_users(
        self,
        role: str | None = None,
        account_status: str | None = None,
        verification_status: str | None = None,
        limit: int = 20,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        expr = None
        for field, val in [
            ("role", role),
            ("account_status", account_status),
            ("verification_status", verification_status),
        ]:
            if val:
                cond = Attr(field).eq(val)
                expr = cond if expr is None else (expr & cond)
        return self._scan_paginated(self.users_table, expr, limit, cursor)

    # --- Donations ---
    def create_donation(self, donation: dict[str, Any]) -> dict[str, Any]:
        item = _to_ddb(donation)
        self.donations_table.put_item(Item=item)
        return _from_ddb(item)

    def get_donation_by_id(self, donation_id: str) -> dict[str, Any] | None:
        resp = self.donations_table.get_item(Key={"donation_id": donation_id})
        item = resp.get("Item")
        return _from_ddb(item) if item else None

    def update_donation(self, donation_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        return self._update_item(self.donations_table, {"donation_id": donation_id}, updates)

    def list_donations(
        self,
        donor_id: str | None = None,
        category: str | None = None,
        status: str | None = None,
        only_available: bool = False,
        limit: int = 20,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        if donor_id and not category and not status and not only_available:
            kwargs: dict[str, Any] = {
                "IndexName": "donor-created-index",
                "KeyConditionExpression": Key("donor_id").eq(donor_id),
                "ScanIndexForward": False,
                "Limit": limit,
            }
            start_key = _decode_cursor(cursor)
            if start_key:
                kwargs["ExclusiveStartKey"] = start_key
            resp = self.donations_table.query(**kwargs)
            items = [_from_ddb(i) for i in resp.get("Items", [])]
            return {
                "items": items,
                "next_cursor": _encode_cursor(resp.get("LastEvaluatedKey")),
                "total": len(items),
            }

        expr = None
        for field, val in [("donor_id", donor_id), ("category", category), ("status", status)]:
            if val:
                cond = Attr(field).eq(val)
                expr = cond if expr is None else (expr & cond)
        if only_available:
            avail_cond = Attr("available_quantity").gt(0) & ~Attr("status").is_in(["Cancelled", "Delivered"])
            expr = avail_cond if expr is None else (expr & avail_cond)
        return self._scan_paginated(self.donations_table, expr, limit, cursor)

    # --- Shelter Requests ---
    def create_request(self, req: dict[str, Any]) -> dict[str, Any]:
        item = _to_ddb(req)
        self.requests_table.put_item(Item=item)
        return _from_ddb(item)

    def get_request_by_id(self, request_id: str) -> dict[str, Any] | None:
        resp = self.requests_table.get_item(Key={"request_id": request_id})
        item = resp.get("Item")
        return _from_ddb(item) if item else None

    def update_request(self, request_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        return self._update_item(self.requests_table, {"request_id": request_id}, updates)

    def list_requests(
        self,
        shelter_id: str | None = None,
        category: str | None = None,
        urgency: str | None = None,
        status: str | None = None,
        only_open: bool = False,
        limit: int = 20,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        if shelter_id and not category and not urgency and not status and not only_open:
            kwargs: dict[str, Any] = {
                "IndexName": "shelter-created-index",
                "KeyConditionExpression": Key("shelter_id").eq(shelter_id),
                "ScanIndexForward": False,
                "Limit": limit,
            }
            start_key = _decode_cursor(cursor)
            if start_key:
                kwargs["ExclusiveStartKey"] = start_key
            resp = self.requests_table.query(**kwargs)
            items = [_from_ddb(i) for i in resp.get("Items", [])]
            return {
                "items": items,
                "next_cursor": _encode_cursor(resp.get("LastEvaluatedKey")),
                "total": len(items),
            }

        expr = None
        for field, val in [
            ("shelter_id", shelter_id),
            ("category", category),
            ("urgency", urgency),
            ("status", status),
        ]:
            if val:
                cond = Attr(field).eq(val)
                expr = cond if expr is None else (expr & cond)
        if only_open:
            open_cond = Attr("remaining_quantity").gt(0) & ~Attr("status").is_in(
                ["Cancelled", "Delivered", "Fulfilled"]
            )
            expr = open_cond if expr is None else (expr & open_cond)
        return self._scan_paginated(self.requests_table, expr, limit, cursor)

    # --- Atomic Match Allocation via TransactWriteItems ---
    def allocate_match_atomic(
        self,
        donation_id: str,
        request_id: str,
        allocated_quantity: int,
        match_record: dict[str, Any],
        new_donation_status: str,
        new_request_status: str,
        now_iso: str,
    ) -> dict[str, Any]:
        serializer = boto3.dynamodb.types.TypeSerializer()
        ddb_match = {k: serializer.serialize(_to_ddb(v)) for k, v in match_record.items() if v is not None}
        try:
            self.client.transact_write_items(
                TransactItems=[
                    {
                        "Update": {
                            "TableName": self._table_name("donations"),
                            "Key": {"donation_id": {"S": donation_id}},
                            "UpdateExpression": (
                                "SET available_quantity = available_quantity - :q, "
                                "#st = :st, updated_at = :now"
                            ),
                            "ConditionExpression": (
                                "available_quantity >= :q AND #st <> :cancelled AND #st <> :delivered"
                            ),
                            "ExpressionAttributeNames": {"#st": "status"},
                            "ExpressionAttributeValues": {
                                ":q": {"N": str(allocated_quantity)},
                                ":st": {"S": new_donation_status},
                                ":now": {"S": now_iso},
                                ":cancelled": {"S": "Cancelled"},
                                ":delivered": {"S": "Delivered"},
                            },
                        }
                    },
                    {
                        "Update": {
                            "TableName": self._table_name("requests"),
                            "Key": {"request_id": {"S": request_id}},
                            "UpdateExpression": (
                                "SET remaining_quantity = remaining_quantity - :q, "
                                "#st = :st, updated_at = :now"
                            ),
                            "ConditionExpression": (
                                "remaining_quantity >= :q AND #st <> :cancelled "
                                "AND #st <> :delivered AND #st <> :fulfilled"
                            ),
                            "ExpressionAttributeNames": {"#st": "status"},
                            "ExpressionAttributeValues": {
                                ":q": {"N": str(allocated_quantity)},
                                ":st": {"S": new_request_status},
                                ":now": {"S": now_iso},
                                ":cancelled": {"S": "Cancelled"},
                                ":delivered": {"S": "Delivered"},
                                ":fulfilled": {"S": "Fulfilled"},
                            },
                        }
                    },
                    {
                        "Put": {
                            "TableName": self._table_name("matches"),
                            "Item": ddb_match,
                            "ConditionExpression": "attribute_not_exists(match_id)",
                        }
                    },
                ]
            )
            return match_record
        except ClientError as exc:
            if exc.response["Error"]["Code"] == "TransactionCanceledException":
                raise ConflictError("Concurrent allocation changed available quantities") from exc
            raise

    def get_match_by_id(self, match_id: str) -> dict[str, Any] | None:
        resp = self.matches_table.get_item(Key={"match_id": match_id})
        item = resp.get("Item")
        return _from_ddb(item) if item else None

    def update_match(self, match_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        return self._update_item(self.matches_table, {"match_id": match_id}, updates)

    def list_matches(
        self,
        donation_id: str | None = None,
        request_id: str | None = None,
        donor_id: str | None = None,
        shelter_id: str | None = None,
        status: str | None = None,
        limit: int = 50,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        expr = None
        for field, val in [
            ("donation_id", donation_id),
            ("request_id", request_id),
            ("donor_id", donor_id),
            ("shelter_id", shelter_id),
            ("status", status),
        ]:
            if val:
                cond = Attr(field).eq(val)
                expr = cond if expr is None else (expr & cond)
        return self._scan_paginated(self.matches_table, expr, limit, cursor)

    # --- Volunteer Assignments ---
    def claim_match_atomic(
        self,
        match_id: str,
        volunteer_id: str,
        assignment_record: dict[str, Any],
        now_iso: str,
    ) -> dict[str, Any]:
        serializer = boto3.dynamodb.types.TypeSerializer()
        ddb_assignment = {
            k: serializer.serialize(_to_ddb(v)) for k, v in assignment_record.items() if v is not None
        }
        try:
            self.client.transact_write_items(
                TransactItems=[
                    {
                        "Update": {
                            "TableName": self._table_name("matches"),
                            "Key": {"match_id": {"S": match_id}},
                            "UpdateExpression": (
                                "SET #st = :assigned, volunteer_id = :vid, updated_at = :now"
                            ),
                            "ConditionExpression": "#st = :matched AND attribute_not_exists(volunteer_id)",
                            "ExpressionAttributeNames": {"#st": "status"},
                            "ExpressionAttributeValues": {
                                ":assigned": {"S": "Pickup Assigned"},
                                ":matched": {"S": "Matched"},
                                ":vid": {"S": volunteer_id},
                                ":now": {"S": now_iso},
                            },
                        }
                    },
                    {
                        "Put": {
                            "TableName": self._table_name("assignments"),
                            "Item": ddb_assignment,
                            "ConditionExpression": "attribute_not_exists(assignment_id)",
                        }
                    },
                ]
            )
            return assignment_record
        except ClientError as exc:
            if exc.response["Error"]["Code"] == "TransactionCanceledException":
                raise ConflictError("This pickup task has already been accepted") from exc
            raise

    def get_assignment_by_id(self, assignment_id: str) -> dict[str, Any] | None:
        resp = self.assignments_table.get_item(Key={"assignment_id": assignment_id})
        item = resp.get("Item")
        return _from_ddb(item) if item else None

    def get_assignment_by_match_id(self, match_id: str) -> dict[str, Any] | None:
        resp = self.assignments_table.query(
            IndexName="match-index",
            KeyConditionExpression=Key("match_id").eq(match_id),
            Limit=1,
        )
        items = resp.get("Items", [])
        return _from_ddb(items[0]) if items else None

    def update_assignment(self, assignment_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        return self._update_item(self.assignments_table, {"assignment_id": assignment_id}, updates)

    def list_assignments(
        self,
        volunteer_id: str | None = None,
        delivery_status: str | None = None,
        limit: int = 50,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        expr = None
        for field, val in [("volunteer_id", volunteer_id), ("delivery_status", delivery_status)]:
            if val:
                cond = Attr(field).eq(val)
                expr = cond if expr is None else (expr & cond)
        return self._scan_paginated(self.assignments_table, expr, limit, cursor, sort_key="assigned_at")

    # --- Notifications ---
    def create_notification(self, notification: dict[str, Any]) -> dict[str, Any]:
        item = _to_ddb(notification)
        self.notifications_table.put_item(Item=item)
        return _from_ddb(item)

    def list_notifications(
        self,
        user_id: str,
        limit: int = 30,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        kwargs: dict[str, Any] = {
            "IndexName": "user-created-index",
            "KeyConditionExpression": Key("user_id").eq(user_id),
            "ScanIndexForward": False,
            "Limit": limit,
        }
        start_key = _decode_cursor(cursor)
        if start_key:
            kwargs["ExclusiveStartKey"] = start_key
        resp = self.notifications_table.query(**kwargs)
        items = [_from_ddb(i) for i in resp.get("Items", [])]
        return {
            "items": items,
            "next_cursor": _encode_cursor(resp.get("LastEvaluatedKey")),
            "total": len(items),
        }

    def mark_notification_read(self, notification_id: str, user_id: str) -> dict[str, Any] | None:
        try:
            resp = self.notifications_table.update_item(
                Key={"notification_id": notification_id},
                UpdateExpression="SET read_status = :t",
                ConditionExpression=Attr("user_id").eq(user_id),
                ExpressionAttributeValues={":t": True},
                ReturnValues="ALL_NEW",
            )
            return _from_ddb(resp.get("Attributes"))
        except ClientError as exc:
            if exc.response["Error"]["Code"] == "ConditionalCheckFailedException":
                return None
            raise

    def mark_all_notifications_read(self, user_id: str) -> int:
        res = self.list_notifications(user_id, limit=100)
        count = 0
        for item in res["items"]:
            if not item.get("read_status"):
                self.mark_notification_read(item["notification_id"], user_id)
                count += 1
        return count

    # --- Audit Logs & Contact ---
    def create_audit_log(self, log: dict[str, Any]) -> dict[str, Any]:
        item = _to_ddb(log)
        self.audit_table.put_item(Item=item)
        return _from_ddb(item)

    def list_audit_logs(self, limit: int = 50, cursor: str | None = None) -> dict[str, Any]:
        return self._scan_paginated(self.audit_table, None, limit, cursor)

    def create_contact_message(self, msg: dict[str, Any]) -> dict[str, Any]:
        item = _to_ddb(msg)
        self.contact_table.put_item(Item=item)
        return _from_ddb(item)

    def list_contact_messages(self, limit: int = 50, cursor: str | None = None) -> dict[str, Any]:
        return self._scan_paginated(self.contact_table, None, limit, cursor)
