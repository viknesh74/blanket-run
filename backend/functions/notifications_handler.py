"""Notification center and media upload Lambda handlers."""

from __future__ import annotations

from typing import Any

from backend.functions.context import AppContext, get_pagination, parse_json_body, require_auth
from backend.utils.errors import NotFoundError, ValidationError
from backend.utils.responses import created, ok


def list_notifications_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    user = require_auth(event, ctx)
    limit, cursor = get_pagination(event)
    res = ctx.repo.list_notifications(user["user_id"], limit=limit, cursor=cursor)
    unread_count = sum(1 for n in res["items"] if not n.get("read_status"))
    return ok({**res, "unread_count": unread_count}, origin)


def mark_notification_read_handler(
    event: dict[str, Any], ctx: AppContext, origin: str | None, notification_id: str
) -> dict[str, Any]:
    user = require_auth(event, ctx)
    updated = ctx.repo.mark_notification_read(notification_id, user["user_id"])
    if not updated:
        raise NotFoundError("Notification not found")
    return ok({"notification": updated}, origin)


def mark_all_read_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    user = require_auth(event, ctx)
    updated_count = ctx.repo.mark_all_notifications_read(user["user_id"])
    return ok({"marked_read": updated_count}, origin)


def upload_image_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    require_auth(event, ctx)
    body = parse_json_body(event)
    image_data = body.get("image_data")
    if not image_data or not isinstance(image_data, str):
        raise ValidationError("image_data base64 string is required")
    content_type = body.get("content_type")
    purpose = body.get("purpose", "donations")
    result = ctx.uploader.upload_base64_image(image_data, content_type, purpose=purpose)
    return created(result, origin)


def presign_upload_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    require_auth(event, ctx)
    body = parse_json_body(event)
    content_type = body.get("content_type")
    if not content_type:
        raise ValidationError("content_type is required")
    purpose = body.get("purpose", "donations")
    return ok(ctx.uploader.create_s3_presigned_put(content_type, purpose=purpose), origin)
