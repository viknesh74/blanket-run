"""Shelter request and delivery confirmation Lambda handlers."""

from __future__ import annotations

import uuid
from typing import Any

from backend.functions.context import AppContext, get_pagination, parse_model, query_param, require_auth
from backend.models.domain import CreateShelterRequestModel, MatchStatus, UpdateShelterRequestModel
from backend.utils.cloudwatch_logger import log_event
from backend.utils.errors import ConflictError, ForbiddenError, NotFoundError, ValidationError
from backend.utils.responses import created, ok
from backend.utils.security import extract_city, sanitize_request_public, utc_now_iso


def create_request_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["shelter"])
    payload = parse_model(event, CreateShelterRequestModel)
    now = utc_now_iso()
    request_id = f"req_{uuid.uuid4().hex[:12]}"

    shelter_name = user.get("shelter_name") or user.get("name")
    verification_status = user.get("verification_status") or "pending"

    req = ctx.repo.create_request(
        {
            "request_id": request_id,
            "shelter_id": user["user_id"],
            "shelter_name": shelter_name,
            "shelter_verification_status": verification_status,
            "category": payload.category.value,
            "requested_quantity": payload.requested_quantity,
            "remaining_quantity": payload.requested_quantity,
            "urgency": payload.urgency.value,
            "delivery_location": payload.delivery_location,
            "delivery_city": extract_city(payload.delivery_location, payload.delivery_city),
            "contact_name": payload.contact_name,
            "contact_phone": payload.contact_phone,
            "notes": payload.notes or "",
            "status": "Pending",
            "is_demo": False,
            "created_at": now,
            "updated_at": now,
        }
    )

    ctx.notifier.notify(
        user_id=user["user_id"],
        title="Supply Request Published",
        message=f"Your request for {payload.requested_quantity} {payload.category.value} is active.",
        event_type="request_created",
        related_id=request_id,
    )
    ctx.notifier.notify_role(
        role="admin",
        title="New Shelter Request Submitted",
        message=f"{shelter_name} requested {payload.requested_quantity} {payload.category.value} ({payload.urgency.value}).",
        event_type="request_created",
        related_id=request_id,
    )

    matches_created = []
    if payload.auto_match:
        match_res = ctx.matcher.run_matching(request_id=request_id)
        matches_created = match_res["matches"]

    latest = ctx.repo.get_request_by_id(request_id)
    log_event(ctx.logger, "INFO", "Shelter request created", request_id=request_id, shelter_id=user["user_id"])
    return created({"request": latest, "matches": matches_created}, origin)


def list_my_requests_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["shelter"])
    limit, cursor = get_pagination(event)
    status = query_param(event, "status")
    res = ctx.repo.list_requests(shelter_id=user["user_id"], status=status, limit=limit, cursor=cursor)
    return ok(res, origin)


def list_open_requests_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    limit, cursor = get_pagination(event)
    category = query_param(event, "category")
    urgency = query_param(event, "urgency")
    res = ctx.repo.list_requests(
        category=category, urgency=urgency, only_open=True, limit=limit, cursor=cursor
    )
    sanitized = []
    for r in res["items"]:
        shelter = ctx.repo.get_user_by_id(r["shelter_id"])
        sanitized.append(sanitize_request_public(r, shelter))
    return ok({"items": sanitized, "next_cursor": res["next_cursor"], "total": res["total"]}, origin)


def get_request_details_handler(
    event: dict[str, Any], ctx: AppContext, origin: str | None, request_id: str
) -> dict[str, Any]:
    user = require_auth(event, ctx)
    req = ctx.repo.get_request_by_id(request_id)
    if not req:
        raise NotFoundError("Shelter request not found")
    if user["role"] != "admin" and req["shelter_id"] != user["user_id"]:
        shelter = ctx.repo.get_user_by_id(req["shelter_id"])
        return ok({"request": sanitize_request_public(req, shelter)}, origin)
    matches = ctx.repo.list_matches(request_id=request_id, limit=50)["items"]
    return ok({"request": req, "matches": matches}, origin)


def update_request_handler(
    event: dict[str, Any], ctx: AppContext, origin: str | None, request_id: str
) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["shelter", "admin"])
    req = ctx.repo.get_request_by_id(request_id)
    if not req:
        raise NotFoundError("Shelter request not found")
    if user["role"] != "admin" and req["shelter_id"] != user["user_id"]:
        raise ForbiddenError("You can only modify your own shelter requests")
    if req["status"] in ("Cancelled", "Delivered"):
        raise ConflictError("Cannot update a cancelled or completed request")

    payload = parse_model(event, UpdateShelterRequestModel)
    updates: dict[str, Any] = {"updated_at": utc_now_iso()}

    if payload.requested_quantity is not None:
        allocated = int(req["requested_quantity"]) - int(req["remaining_quantity"])
        if payload.requested_quantity < allocated:
            raise ValidationError(
                f"Requested quantity cannot be lower than already matched quantity ({allocated})"
            )
        updates["requested_quantity"] = payload.requested_quantity
        updates["remaining_quantity"] = payload.requested_quantity - allocated
    if payload.urgency is not None:
        updates["urgency"] = payload.urgency.value
    if payload.delivery_location is not None:
        updates["delivery_location"] = payload.delivery_location
        if payload.delivery_city is None:
            updates["delivery_city"] = extract_city(payload.delivery_location)
    if payload.delivery_city is not None:
        updates["delivery_city"] = payload.delivery_city
    if payload.contact_name is not None:
        updates["contact_name"] = payload.contact_name
    if payload.contact_phone is not None:
        updates["contact_phone"] = payload.contact_phone
    if payload.notes is not None:
        updates["notes"] = payload.notes

    updated = ctx.repo.update_request(request_id, updates)
    return ok({"request": updated}, origin)


def cancel_request_handler(
    event: dict[str, Any], ctx: AppContext, origin: str | None, request_id: str
) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["shelter", "admin"])
    req = ctx.repo.get_request_by_id(request_id)
    if not req:
        raise NotFoundError("Shelter request not found")
    if user["role"] != "admin" and req["shelter_id"] != user["user_id"]:
        raise ForbiddenError("You can only cancel your own shelter requests")
    if req["status"] == "Cancelled":
        return ok({"request": req}, origin)

    matches = ctx.repo.list_matches(request_id=request_id, limit=50)["items"]
    active_in_progress = [
        m for m in matches if m.get("status") in ("Pickup Assigned", "Collected", "In Transit", "Delivered")
    ]
    if active_in_progress:
        raise ConflictError(
            "Cannot cancel a request with active pickups or completed deliveries"
        )

    now = utc_now_iso()
    for m in matches:
        if m.get("status") == "Matched":
            ctx.repo.update_match(m["match_id"], {"status": "Cancelled", "updated_at": now})
            don = ctx.repo.get_donation_by_id(m["donation_id"])
            if don:
                new_avail = int(don["available_quantity"]) + int(m["allocated_quantity"])
                ctx.repo.update_donation(don["donation_id"], {"available_quantity": new_avail, "updated_at": now})
                ctx.matcher.sync_parent_statuses(don["donation_id"], request_id, now)

    updated = ctx.repo.update_request(
        request_id,
        {"status": "Cancelled", "remaining_quantity": 0, "updated_at": now},
    )
    if user["role"] == "admin":
        ctx.repo.create_audit_log(
            {
                "log_id": f"aud_{uuid.uuid4().hex[:12]}",
                "actor_id": user["user_id"],
                "actor_role": "admin",
                "action": "CANCEL_REQUEST",
                "target_type": "request",
                "target_id": request_id,
                "details": "Admin cancelled shelter request",
                "created_at": now,
            }
        )
    return ok({"request": updated}, origin)


def list_shelter_matches_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["shelter"])
    limit, cursor = get_pagination(event)
    res = ctx.repo.list_matches(shelter_id=user["user_id"], limit=limit, cursor=cursor)
    enriched = []
    for m in res["items"]:
        don = ctx.repo.get_donation_by_id(m["donation_id"])
        assignment = ctx.repo.get_assignment_by_match_id(m["match_id"])
        volunteer = (
            ctx.repo.get_user_by_id(assignment["volunteer_id"]) if assignment and assignment.get("volunteer_id") else None
        )
        enriched.append(
            {
                **m,
                "pickup_area": (don or {}).get("pickup_city", ""),
                "condition": (don or {}).get("condition", ""),
                "volunteer_name": volunteer.get("name") if volunteer else None,
                "assignment": (
                    {
                        "assignment_id": assignment["assignment_id"],
                        "pickup_status": assignment["pickup_status"],
                        "delivery_status": assignment["delivery_status"],
                        "proof_image_url": assignment.get("proof_image_url"),
                        "delivery_notes": assignment.get("delivery_notes"),
                        "assigned_at": assignment.get("assigned_at"),
                        "collected_at": assignment.get("collected_at"),
                        "delivered_at": assignment.get("delivered_at"),
                        "completed_at": assignment.get("completed_at"),
                    }
                    if assignment
                    else None
                ),
            }
        )
    return ok({"items": enriched, "next_cursor": res["next_cursor"], "total": res["total"]}, origin)


def confirm_delivery_handler(
    event: dict[str, Any], ctx: AppContext, origin: str | None, match_id: str
) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["shelter", "admin"])
    match = ctx.repo.get_match_by_id(match_id)
    if not match:
        raise NotFoundError("Match not found")
    if user["role"] != "admin" and match["shelter_id"] != user["user_id"]:
        raise ForbiddenError("You can only confirm deliveries addressed to your shelter")
    if match.get("status") not in (MatchStatus.IN_TRANSIT.value, MatchStatus.DELIVERED.value):
        raise ConflictError("Delivery can only be confirmed after a volunteer marks it In Transit or Delivered")

    now = utc_now_iso()
    updated_match = ctx.repo.update_match(
        match_id,
        {
            "status": MatchStatus.DELIVERED.value,
            "shelter_confirmed": True,
            "confirmed_at": now,
            "updated_at": now,
        },
    )
    assignment = ctx.repo.get_assignment_by_match_id(match_id)
    if assignment:
        ctx.repo.update_assignment(
            assignment["assignment_id"],
            {
                "delivery_status": "confirmed",
                "delivered_at": assignment.get("delivered_at") or now,
                "completed_at": now,
            },
        )
        ctx.notifier.notify(
            user_id=assignment["volunteer_id"],
            title="Delivery Confirmed by Shelter",
            message=f"Thank you! Shelter confirmed receipt of {match['allocated_quantity']} {match['category']}.",
            event_type="delivery_confirmed",
            related_id=match_id,
        )

    ctx.matcher.sync_parent_statuses(match["donation_id"], match["request_id"], now)
    ctx.notifier.notify(
        user_id=match["donor_id"],
        title="Donation Completed!",
        message=f"Your {match['allocated_quantity']} {match['category']} were received and confirmed by the shelter.",
        event_type="delivery_confirmed",
        related_id=match["donation_id"],
    )

    return ok({"match": updated_match}, origin)
