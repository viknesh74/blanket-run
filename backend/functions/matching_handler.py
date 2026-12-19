"""Matching engine Lambda handlers."""

from __future__ import annotations

import uuid
from typing import Any

from backend.functions.context import AppContext, get_pagination, parse_model, query_param, require_auth
from backend.models.domain import AllocateMatchRequest, RunMatchingRequest
from backend.utils.errors import ForbiddenError, NotFoundError
from backend.utils.responses import created, ok
from backend.utils.security import sanitize_donation_public, utc_now_iso


def find_candidates_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    require_auth(event, ctx, allowed_roles=["admin", "shelter", "donor"])
    category = query_param(event, "category")
    request_id = query_param(event, "request_id")
    if request_id and not category:
        req = ctx.repo.get_request_by_id(request_id)
        if req:
            category = req.get("category")
    res = ctx.repo.list_donations(category=category, only_available=True, limit=50)
    return ok({"items": [sanitize_donation_public(d) for d in res["items"]], "total": res["total"]}, origin)


def run_matching_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["admin", "donor", "shelter"])
    payload = parse_model(event, RunMatchingRequest)
    result = ctx.matcher.run_matching(
        category=payload.category.value if payload.category else None,
        request_id=payload.request_id,
        donation_id=payload.donation_id,
    )
    if result["matches_created"] > 0:
        ctx.notifier.notify_role(
            role="volunteer",
            title="New Matched Pickups Ready",
            message=f"{result['matches_created']} new donation match(es) are ready for volunteer pickup.",
            event_type="task_available",
        )
    if user["role"] == "admin":
        ctx.repo.create_audit_log(
            {
                "log_id": f"aud_{uuid.uuid4().hex[:12]}",
                "actor_id": user["user_id"],
                "actor_role": "admin",
                "action": "RUN_MATCHING",
                "target_type": "matching",
                "target_id": payload.request_id or payload.donation_id or "global",
                "details": f"Matched {result['matches_created']} allocations ({result['total_units_allocated']} units)",
                "created_at": utc_now_iso(),
            }
        )
    return ok(result, origin)


def allocate_match_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["admin", "donor"])
    payload = parse_model(event, AllocateMatchRequest)
    if user["role"] == "donor":
        don = ctx.repo.get_donation_by_id(payload.donation_id)
        if not don or don["donor_id"] != user["user_id"]:
            raise ForbiddenError("Donors can only allocate their own donations")
    match_rec = ctx.matcher.allocate_specific(
        donation_id=payload.donation_id,
        request_id=payload.request_id,
        requested_alloc=payload.quantity,
    )
    ctx.notifier.notify_role(
        role="volunteer",
        title="New Pickup Task Available",
        message=f"{match_rec['allocated_quantity']} {match_rec['category']} ready for pickup.",
        event_type="task_available",
        related_id=match_rec["match_id"],
    )
    return created({"match": match_rec}, origin)


def list_matches_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    user = require_auth(event, ctx)
    limit, cursor = get_pagination(event)
    status = query_param(event, "status")
    role = user["role"]

    if role == "admin":
        res = ctx.repo.list_matches(status=status, limit=limit, cursor=cursor)
    elif role == "donor":
        res = ctx.repo.list_matches(donor_id=user["user_id"], status=status, limit=limit, cursor=cursor)
    elif role == "shelter":
        res = ctx.repo.list_matches(shelter_id=user["user_id"], status=status, limit=limit, cursor=cursor)
    else:
        res = ctx.repo.list_matches(status="Matched", limit=limit, cursor=cursor)

    return ok(res, origin)


def get_match_status_handler(
    event: dict[str, Any], ctx: AppContext, origin: str | None, match_id: str
) -> dict[str, Any]:
    user = require_auth(event, ctx)
    match = ctx.repo.get_match_by_id(match_id)
    if not match:
        raise NotFoundError("Match not found")
    role = user["role"]
    uid = user["user_id"]
    if role != "admin" and uid not in (match.get("donor_id"), match.get("shelter_id"), match.get("volunteer_id")):
        raise ForbiddenError("Not authorized to view this match")
    assignment = ctx.repo.get_assignment_by_match_id(match_id)
    return ok({"match": match, "assignment": assignment}, origin)
