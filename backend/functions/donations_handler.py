"""Donations Lambda handlers."""

from __future__ import annotations

import uuid
from typing import Any

from backend.functions.context import AppContext, get_pagination, parse_model, query_param, require_auth
from backend.models.domain import CreateDonationRequest, MatchStatus, UpdateDonationRequest
from backend.utils.cloudwatch_logger import log_event
from backend.utils.errors import ConflictError, ForbiddenError, NotFoundError, ValidationError
from backend.utils.responses import created, ok
from backend.utils.security import extract_city, sanitize_donation_public, utc_now_iso


def create_donation_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["donor"])
    payload = parse_model(event, CreateDonationRequest)
    now = utc_now_iso()
    donation_id = f"don_{uuid.uuid4().hex[:12]}"

    donation = ctx.repo.create_donation(
        {
            "donation_id": donation_id,
            "donor_id": user["user_id"],
            "category": payload.category.value,
            "quantity": payload.quantity,
            "available_quantity": payload.quantity,
            "condition": payload.condition.value,
            "pickup_location": payload.pickup_location,
            "pickup_city": extract_city(payload.pickup_location, payload.pickup_city),
            "notes": payload.notes or "",
            "image_url": payload.image_url,
            "status": MatchStatus.PENDING.value,
            "is_completed": False,
            "is_demo": False,
            "created_at": now,
            "updated_at": now,
        }
    )

    ctx.notifier.notify(
        user_id=user["user_id"],
        title="Donation Registered",
        message=f"Thank you! Your donation of {payload.quantity} {payload.category.value} is live.",
        event_type="donation_created",
        related_id=donation_id,
    )

    matches_created = []
    if payload.preferred_request_id:
        match_rec = ctx.matcher.allocate_specific(donation_id, payload.preferred_request_id)
        matches_created.append(match_rec)
    elif payload.auto_match:
        match_res = ctx.matcher.run_matching(donation_id=donation_id)
        matches_created = match_res["matches"]

    if matches_created:
        ctx.notifier.notify_role(
            role="volunteer",
            title="New Pickup Tasks Available",
            message=f"{payload.category.value} matched in {donation.get('pickup_city', 'your area')} and ready for pickup.",
            event_type="task_available",
            related_id=matches_created[0]["match_id"],
        )

    latest = ctx.repo.get_donation_by_id(donation_id)
    log_event(ctx.logger, "INFO", "Donation created", donation_id=donation_id, donor_id=user["user_id"])
    return created({"donation": latest, "matches": matches_created}, origin)


def list_my_donations_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["donor"])
    limit, cursor = get_pagination(event)
    status = query_param(event, "status")
    category = query_param(event, "category")
    res = ctx.repo.list_donations(
        donor_id=user["user_id"],
        status=status,
        category=category,
        limit=limit,
        cursor=cursor,
    )
    enriched = []
    for don in res["items"]:
        matches = ctx.repo.list_matches(donation_id=don["donation_id"], limit=50)["items"]
        enriched.append({**don, "matches": matches})
    return ok({"items": enriched, "next_cursor": res["next_cursor"], "total": res["total"]}, origin)


def list_available_donations_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    limit, cursor = get_pagination(event)
    category = query_param(event, "category")
    res = ctx.repo.list_donations(category=category, only_available=True, limit=limit, cursor=cursor)
    return ok(
        {
            "items": [sanitize_donation_public(d) for d in res["items"]],
            "next_cursor": res["next_cursor"],
            "total": res["total"],
        },
        origin,
    )


def get_donation_details_handler(
    event: dict[str, Any], ctx: AppContext, origin: str | None, donation_id: str
) -> dict[str, Any]:
    user = require_auth(event, ctx)
    don = ctx.repo.get_donation_by_id(donation_id)
    if not don:
        raise NotFoundError("Donation not found")

    role = user.get("role")
    is_owner = don["donor_id"] == user["user_id"]
    if role != "admin" and not is_owner:
        # Check if user is a shelter/volunteer involved in a match for this donation
        matches = ctx.repo.list_matches(donation_id=donation_id, limit=50)["items"]
        involved = any(
            m.get("shelter_id") == user["user_id"] or m.get("volunteer_id") == user["user_id"]
            for m in matches
        )
        if not involved:
            raise ForbiddenError("Not authorized to view private donation details")
    else:
        matches = ctx.repo.list_matches(donation_id=donation_id, limit=50)["items"]

    enriched_matches = []
    for m in matches:
        req = ctx.repo.get_request_by_id(m["request_id"])
        assignment = ctx.repo.get_assignment_by_match_id(m["match_id"])
        enriched_matches.append(
            {
                **m,
                "shelter_name": (req or {}).get("shelter_name", "Partner Shelter"),
                "delivery_area": (req or {}).get("delivery_city", ""),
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

    return ok({"donation": don, "matches": enriched_matches}, origin)


def update_donation_handler(
    event: dict[str, Any], ctx: AppContext, origin: str | None, donation_id: str
) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["donor", "admin"])
    don = ctx.repo.get_donation_by_id(donation_id)
    if not don:
        raise NotFoundError("Donation not found")
    if user["role"] != "admin" and don["donor_id"] != user["user_id"]:
        raise ForbiddenError("You can only modify your own donations")
    if don["status"] in ("Cancelled", "Delivered"):
        raise ConflictError("Cannot update a cancelled or delivered donation")

    payload = parse_model(event, UpdateDonationRequest)
    updates: dict[str, Any] = {"updated_at": utc_now_iso()}

    if payload.quantity is not None:
        allocated = int(don["quantity"]) - int(don["available_quantity"])
        if payload.quantity < allocated:
            raise ValidationError(
                f"Quantity cannot be reduced below already matched quantity ({allocated})"
            )
        updates["quantity"] = payload.quantity
        updates["available_quantity"] = payload.quantity - allocated
    if payload.condition is not None:
        updates["condition"] = payload.condition.value
    if payload.pickup_location is not None:
        updates["pickup_location"] = payload.pickup_location
        if payload.pickup_city is None:
            updates["pickup_city"] = extract_city(payload.pickup_location)
    if payload.pickup_city is not None:
        updates["pickup_city"] = payload.pickup_city
    if payload.notes is not None:
        updates["notes"] = payload.notes
    if payload.image_url is not None:
        updates["image_url"] = payload.image_url

    updated = ctx.repo.update_donation(donation_id, updates)
    return ok({"donation": updated}, origin)


def cancel_donation_handler(
    event: dict[str, Any], ctx: AppContext, origin: str | None, donation_id: str
) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["donor", "admin"])
    don = ctx.repo.get_donation_by_id(donation_id)
    if not don:
        raise NotFoundError("Donation not found")
    if user["role"] != "admin" and don["donor_id"] != user["user_id"]:
        raise ForbiddenError("You can only cancel your own donations")
    if don["status"] == "Cancelled":
        return ok({"donation": don}, origin)

    matches = ctx.repo.list_matches(donation_id=donation_id, limit=50)["items"]
    active_in_progress = [
        m for m in matches if m.get("status") in ("Pickup Assigned", "Collected", "In Transit", "Delivered")
    ]
    if active_in_progress:
        raise ConflictError(
            "Cannot cancel a donation that already has an active pickup or completed delivery"
        )

    now = utc_now_iso()
    for m in matches:
        if m.get("status") == "Matched":
            ctx.repo.update_match(m["match_id"], {"status": "Cancelled", "updated_at": now})
            req = ctx.repo.get_request_by_id(m["request_id"])
            if req:
                new_rem = int(req["remaining_quantity"]) + int(m["allocated_quantity"])
                ctx.repo.update_request(req["request_id"], {"remaining_quantity": new_rem, "updated_at": now})
                ctx.matcher.sync_parent_statuses(donation_id, req["request_id"], now)

    updated = ctx.repo.update_donation(
        donation_id,
        {"status": "Cancelled", "available_quantity": 0, "updated_at": now},
    )
    if user["role"] == "admin":
        ctx.repo.create_audit_log(
            {
                "log_id": f"aud_{uuid.uuid4().hex[:12]}",
                "actor_id": user["user_id"],
                "actor_role": "admin",
                "action": "CANCEL_DONATION",
                "target_type": "donation",
                "target_id": donation_id,
                "details": "Admin cancelled donation",
                "created_at": now,
            }
        )
    return ok({"donation": updated}, origin)
