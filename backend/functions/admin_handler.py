"""Administrator platform management, verification, and analytics handlers."""

from __future__ import annotations

import uuid
from typing import Any

from backend.functions.context import AppContext, get_pagination, parse_json_body, parse_model, query_param, require_auth
from backend.functions.public_handler import compute_platform_analytics
from backend.models.domain import AdminUserUpdateRequest, DeliveryStatus, PickupStatus
from backend.utils.cloudwatch_logger import log_event
from backend.utils.errors import NotFoundError, ValidationError
from backend.utils.responses import created, ok
from backend.utils.security import sanitize_user_self, utc_now_iso


def admin_stats_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    require_auth(event, ctx, allowed_roles=["admin"])
    analytics = compute_platform_analytics(ctx)
    audit_recent = ctx.repo.list_audit_logs(limit=10)["items"]
    return ok({**analytics, "recent_audit_logs": audit_recent}, origin)


def admin_list_users_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    require_auth(event, ctx, allowed_roles=["admin"])
    limit, cursor = get_pagination(event)
    role = query_param(event, "role")
    account_status = query_param(event, "account_status")
    verification_status = query_param(event, "verification_status")
    res = ctx.repo.list_users(
        role=role,
        account_status=account_status,
        verification_status=verification_status,
        limit=limit,
        cursor=cursor,
    )
    return ok(
        {
            "items": [sanitize_user_self(u) for u in res["items"]],
            "next_cursor": res["next_cursor"],
            "total": res["total"],
        },
        origin,
    )


def admin_update_user_handler(
    event: dict[str, Any], ctx: AppContext, origin: str | None, user_id: str
) -> dict[str, Any]:
    admin_user = require_auth(event, ctx, allowed_roles=["admin"])
    target = ctx.repo.get_user_by_id(user_id)
    if not target:
        raise NotFoundError("User not found")

    payload = parse_model(event, AdminUserUpdateRequest)
    if payload.account_status and user_id == admin_user["user_id"] and payload.account_status.value == "suspended":
        raise ValidationError("Administrators cannot suspend their own account")

    now = utc_now_iso()
    updates: dict[str, Any] = {"updated_at": now}
    actions: list[str] = []

    if payload.account_status is not None:
        updates["account_status"] = payload.account_status.value
        actions.append(f"account_status={payload.account_status.value}")

    if payload.verification_status is not None:
        if target.get("role") != "shelter":
            raise ValidationError("Verification status applies only to shelter accounts")
        updates["verification_status"] = payload.verification_status.value
        actions.append(f"verification_status={payload.verification_status.value}")

    updated = ctx.repo.update_user(user_id, updates)

    # Sync verification status onto existing shelter requests
    if payload.verification_status is not None:
        reqs = ctx.repo.list_requests(shelter_id=user_id, limit=100)["items"]
        for r in reqs:
            ctx.repo.update_request(
                r["request_id"],
                {"shelter_verification_status": payload.verification_status.value, "updated_at": now},
            )
        ctx.notifier.notify(
            user_id=user_id,
            title=f"Shelter Verification: {payload.verification_status.value.title()}",
            message=(
                "Your shelter account has been verified by Blanket Run administrators."
                if payload.verification_status.value == "verified"
                else f"Your shelter verification status is now {payload.verification_status.value}."
            ),
            event_type="shelter_verification",
            related_id=user_id,
        )

    ctx.repo.create_audit_log(
        {
            "log_id": f"aud_{uuid.uuid4().hex[:12]}",
            "actor_id": admin_user["user_id"],
            "actor_role": "admin",
            "action": "UPDATE_USER",
            "target_type": "user",
            "target_id": user_id,
            "details": f"{', '.join(actions)} | reason: {payload.reason or 'N/A'}",
            "created_at": now,
        }
    )
    log_event(ctx.logger, "INFO", "Admin updated user", target_user_id=user_id, admin_id=admin_user["user_id"])
    return ok({"user": sanitize_user_self(updated)}, origin)


def admin_list_donations_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    require_auth(event, ctx, allowed_roles=["admin"])
    limit, cursor = get_pagination(event)
    status = query_param(event, "status")
    category = query_param(event, "category")
    res = ctx.repo.list_donations(status=status, category=category, limit=limit, cursor=cursor)
    enriched = []
    for d in res["items"]:
        donor = ctx.repo.get_user_by_id(d["donor_id"])
        enriched.append({**d, "donor_name": (donor or {}).get("name", "Donor")})
    return ok({"items": enriched, "next_cursor": res["next_cursor"], "total": res["total"]}, origin)


def admin_list_requests_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    require_auth(event, ctx, allowed_roles=["admin"])
    limit, cursor = get_pagination(event)
    status = query_param(event, "status")
    category = query_param(event, "category")
    urgency = query_param(event, "urgency")
    res = ctx.repo.list_requests(
        status=status, category=category, urgency=urgency, limit=limit, cursor=cursor
    )
    return ok(res, origin)


def admin_list_deliveries_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    require_auth(event, ctx, allowed_roles=["admin"])
    limit, cursor = get_pagination(event)
    status = query_param(event, "status")
    res = ctx.repo.list_matches(status=status, limit=limit, cursor=cursor)
    enriched = []
    for m in res["items"]:
        don = ctx.repo.get_donation_by_id(m["donation_id"])
        req = ctx.repo.get_request_by_id(m["request_id"])
        donor = ctx.repo.get_user_by_id(m["donor_id"])
        assignment = ctx.repo.get_assignment_by_match_id(m["match_id"])
        volunteer = (
            ctx.repo.get_user_by_id(assignment["volunteer_id"]) if assignment and assignment.get("volunteer_id") else None
        )
        enriched.append(
            {
                **m,
                "donor_name": (donor or {}).get("name", "Donor"),
                "shelter_name": (req or {}).get("shelter_name", "Partner Shelter"),
                "pickup_city": (don or {}).get("pickup_city", ""),
                "delivery_city": (req or {}).get("delivery_city", ""),
                "volunteer_name": (volunteer or {}).get("name"),
                "assignment": assignment,
            }
        )
    return ok({"items": enriched, "next_cursor": res["next_cursor"], "total": res["total"]}, origin)


def admin_reports_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    require_auth(event, ctx, allowed_roles=["admin"])
    analytics = compute_platform_analytics(ctx)
    audit_logs = ctx.repo.list_audit_logs(limit=50)["items"]
    contact_messages = ctx.repo.list_contact_messages(limit=50)["items"]
    volunteers = ctx.repo.list_users(role="volunteer", limit=100)["items"]
    volunteer_leaderboard = []
    for v in volunteers:
        v_assigns = ctx.repo.list_assignments(volunteer_id=v["user_id"], limit=100)["items"]
        completed = sum(1 for a in v_assigns if a.get("delivery_status") in ("delivered", "confirmed"))
        volunteer_leaderboard.append(
            {
                "user_id": v["user_id"],
                "name": v["name"],
                "city": v.get("city", ""),
                "vehicle_type": v.get("vehicle_type", ""),
                "total_assignments": len(v_assigns),
                "completed_deliveries": completed,
            }
        )
    return ok(
        {
            **analytics,
            "audit_logs": audit_logs,
            "contact_messages": contact_messages,
            "volunteer_performance": volunteer_leaderboard,
        },
        origin,
    )


def admin_assign_volunteer_handler(
    event: dict[str, Any], ctx: AppContext, origin: str | None, match_id: str
) -> dict[str, Any]:
    admin_user = require_auth(event, ctx, allowed_roles=["admin"])
    body = parse_json_body(event)
    volunteer_id = body.get("volunteer_id")
    if not volunteer_id:
        raise ValidationError("volunteer_id is required")

    volunteer = ctx.repo.get_user_by_id(str(volunteer_id))
    if not volunteer or volunteer.get("role") != "volunteer" or volunteer.get("account_status") != "active":
        raise ValidationError("Selected user is not an active volunteer")

    match = ctx.repo.get_match_by_id(match_id)
    if not match:
        raise NotFoundError("Match not found")

    now = utc_now_iso()
    assignment_record = {
        "assignment_id": f"asg_{uuid.uuid4().hex[:12]}",
        "volunteer_id": volunteer["user_id"],
        "match_id": match_id,
        "pickup_status": PickupStatus.ASSIGNED.value,
        "delivery_status": DeliveryStatus.PENDING.value,
        "proof_image_url": None,
        "delivery_notes": "Assigned by platform administrator",
        "is_demo": bool(match.get("is_demo")),
        "assigned_at": now,
    }
    created_assignment = ctx.repo.claim_match_atomic(
        match_id=match_id,
        volunteer_id=volunteer["user_id"],
        assignment_record=assignment_record,
        now_iso=now,
    )
    ctx.matcher.sync_parent_statuses(match["donation_id"], match["request_id"], now)
    ctx.notifier.notify(
        user_id=volunteer["user_id"],
        title="New Pickup Assigned by Admin",
        message=f"You have been assigned to deliver {match['allocated_quantity']} {match['category']}.",
        event_type="pickup_assigned",
        related_id=match_id,
    )
    ctx.repo.create_audit_log(
        {
            "log_id": f"aud_{uuid.uuid4().hex[:12]}",
            "actor_id": admin_user["user_id"],
            "actor_role": "admin",
            "action": "ASSIGN_VOLUNTEER",
            "target_type": "match",
            "target_id": match_id,
            "details": f"Assigned volunteer {volunteer['name']} ({volunteer['user_id']})",
            "created_at": now,
        }
    )
    return created({"assignment": created_assignment}, origin)

