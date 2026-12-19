"""Authentication and user profile Lambda handlers."""

from __future__ import annotations

from typing import Any

from backend.functions.context import AppContext, parse_model, require_auth
from backend.models.domain import LoginRequest, RegisterRequest, UpdateProfileRequest
from backend.utils.cloudwatch_logger import log_event
from backend.utils.responses import created, ok
from backend.utils.security import extract_city, sanitize_user_self, utc_now_iso


def register_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    payload = parse_model(event, RegisterRequest)
    result = ctx.auth.register(payload)
    user = result["user"]
    if user["role"] == "shelter":
        ctx.notifier.notify_role(
            role="admin",
            title="New Shelter Pending Verification",
            message=f"{user.get('shelter_name') or user['name']} registered and awaits verification.",
            event_type="shelter_registered",
            related_id=user["user_id"],
        )
    log_event(ctx.logger, "INFO", "User registered", user_id=user["user_id"], role=user["role"])
    return created(result, origin)


def login_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    payload = parse_model(event, LoginRequest)
    result = ctx.auth.login(payload)
    log_event(ctx.logger, "INFO", "User logged in", user_id=result["user"]["user_id"], role=result["user"]["role"])
    return ok(result, origin)


def get_me_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    user = require_auth(event, ctx)
    return ok({"user": sanitize_user_self(user)}, origin)


def update_profile_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    user = require_auth(event, ctx)
    payload = parse_model(event, UpdateProfileRequest)
    updates = {k: v for k, v in payload.model_dump().items() if v is not None}
    if "address" in updates and "city" not in updates:
        updates["city"] = extract_city(updates["address"])
    updates["updated_at"] = utc_now_iso()
    updated = ctx.repo.update_user(user["user_id"], updates)

    # Keep shelter display name synced on open shelter requests
    if user.get("role") == "shelter" and "shelter_name" in updates:
        reqs = ctx.repo.list_requests(shelter_id=user["user_id"], limit=100)["items"]
        for r in reqs:
            ctx.repo.update_request(r["request_id"], {"shelter_name": updates["shelter_name"]})

    return ok({"user": sanitize_user_self(updated)}, origin)
