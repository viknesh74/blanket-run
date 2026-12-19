"""Volunteer pickup, delivery tracking, and contribution statistics handlers."""

from __future__ import annotations

import uuid
from typing import Any

from backend.functions.context import AppContext, get_pagination, parse_model, query_param, require_auth
from backend.models.domain import DeliveryStatus, MatchStatus, PickupStatus, VolunteerStatusUpdateRequest
from backend.utils.cloudwatch_logger import log_event
from backend.utils.errors import ConflictError, ForbiddenError, NotFoundError, ValidationError
from backend.utils.responses import created, ok
from backend.utils.security import utc_now_iso


def list_available_tasks_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    require_auth(event, ctx, allowed_roles=["volunteer", "admin"])
    limit, cursor = get_pagination(event)
    res = ctx.repo.list_matches(status=MatchStatus.MATCHED.value, limit=limit, cursor=cursor)

    tasks = []
    for m in res["items"]:
        if m.get("volunteer_id"):
            continue
        don = ctx.repo.get_donation_by_id(m["donation_id"])
        req = ctx.repo.get_request_by_id(m["request_id"])
        # Privacy: NEVER expose donor/shelter private phone or exact street address before claiming
        tasks.append(
            {
                "match_id": m["match_id"],
                "category": m["category"],
                "allocated_quantity": m["allocated_quantity"],
                "status": m["status"],
                "match_score": m.get("match_score", 0),
                "condition": (don or {}).get("condition", "Good"),
                "pickup_area": (don or {}).get("pickup_city", "Local Area"),
                "delivery_area": (req or {}).get("delivery_city", "Local Area"),
                "shelter_name": (req or {}).get("shelter_name", "Partner Shelter"),
                "urgency": (req or {}).get("urgency", "medium"),
                "created_at": m["created_at"],
            }
        )

    return ok({"items": tasks, "next_cursor": res["next_cursor"], "total": len(tasks)}, origin)


def accept_task_handler(
    event: dict[str, Any], ctx: AppContext, origin: str | None, match_id: str
) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["volunteer"])
    match = ctx.repo.get_match_by_id(match_id)
    if not match:
        raise NotFoundError("Matched pickup task not found")

    now = utc_now_iso()
    assignment_record = {
        "assignment_id": f"asg_{uuid.uuid4().hex[:12]}",
        "volunteer_id": user["user_id"],
        "match_id": match_id,
        "pickup_status": PickupStatus.ASSIGNED.value,
        "delivery_status": DeliveryStatus.PENDING.value,
        "proof_image_url": None,
        "delivery_notes": "",
        "is_demo": bool(match.get("is_demo")),
        "assigned_at": now,
    }
    created_assignment = ctx.repo.claim_match_atomic(
        match_id=match_id,
        volunteer_id=user["user_id"],
        assignment_record=assignment_record,
        now_iso=now,
    )
    ctx.matcher.sync_parent_statuses(match["donation_id"], match["request_id"], now)

    ctx.notifier.notify(
        user_id=match["donor_id"],
        title="Volunteer Assigned for Pickup",
        message=f"Volunteer {user['name']} accepted your pickup of {match['allocated_quantity']} {match['category']}.",
        event_type="pickup_assigned",
        related_id=match_id,
    )
    ctx.notifier.notify(
        user_id=match["shelter_id"],
        title="Volunteer Assigned for Your Delivery",
        message=f"Volunteer {user['name']} is coordinating pickup of {match['allocated_quantity']} {match['category']}.",
        event_type="pickup_assigned",
        related_id=match_id,
    )
    log_event(ctx.logger, "INFO", "Volunteer accepted pickup", match_id=match_id, volunteer_id=user["user_id"])
    return created({"assignment": created_assignment}, origin)


def _enrich_authorized_assignment(ctx: AppContext, assignment: dict[str, Any]) -> dict[str, Any]:
    match = ctx.repo.get_match_by_id(assignment["match_id"])
    don = ctx.repo.get_donation_by_id(match["donation_id"]) if match else None
    req = ctx.repo.get_request_by_id(match["request_id"]) if match else None
    donor = ctx.repo.get_user_by_id(match["donor_id"]) if match else None
    shelter = ctx.repo.get_user_by_id(match["shelter_id"]) if match else None
    return {
        **assignment,
        "match": match,
        "category": (match or {}).get("category"),
        "allocated_quantity": (match or {}).get("allocated_quantity"),
        "match_status": (match or {}).get("status"),
        "shelter_confirmed": bool((match or {}).get("shelter_confirmed", False)),
        "pickup_details": {
            "location": (don or {}).get("pickup_location"),
            "area": (don or {}).get("pickup_city"),
            "condition": (don or {}).get("condition"),
            "notes": (don or {}).get("notes"),
            "donor_name": (donor or {}).get("name"),
            "donor_phone": (donor or {}).get("phone"),
        },
        "delivery_details": {
            "shelter_name": (req or {}).get("shelter_name") or (shelter or {}).get("shelter_name"),
            "location": (req or {}).get("delivery_location"),
            "area": (req or {}).get("delivery_city"),
            "urgency": (req or {}).get("urgency"),
            "contact_name": (req or {}).get("contact_name") or (shelter or {}).get("name"),
            "contact_phone": (req or {}).get("contact_phone") or (shelter or {}).get("phone"),
        },
    }


def list_my_assignments_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["volunteer"])
    limit, cursor = get_pagination(event)
    status_filter = query_param(event, "delivery_status")
    res = ctx.repo.list_assignments(
        volunteer_id=user["user_id"], delivery_status=status_filter, limit=limit, cursor=cursor
    )
    enriched = [_enrich_authorized_assignment(ctx, a) for a in res["items"]]
    return ok({"items": enriched, "next_cursor": res["next_cursor"], "total": res["total"]}, origin)


def update_pickup_status_handler(
    event: dict[str, Any], ctx: AppContext, origin: str | None, assignment_id: str
) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["volunteer"])
    assignment = ctx.repo.get_assignment_by_id(assignment_id)
    if not assignment:
        raise NotFoundError("Assignment not found")
    if assignment["volunteer_id"] != user["user_id"]:
        raise ForbiddenError("You can only update your own pickup assignments")

    payload = parse_model(event, VolunteerStatusUpdateRequest)
    target = payload.status.lower().strip()
    if target != PickupStatus.COLLECTED.value:
        raise ValidationError("Pickup status can only be updated to 'collected'")
    if assignment["pickup_status"] == PickupStatus.COLLECTED.value:
        raise ConflictError("Pickup is already marked as collected")

    now = utc_now_iso()
    updated = ctx.repo.update_assignment(
        assignment_id,
        {
            "pickup_status": PickupStatus.COLLECTED.value,
            "collected_at": now,
            "delivery_notes": payload.notes if payload.notes is not None else assignment.get("delivery_notes"),
        },
    )
    match = ctx.repo.get_match_by_id(assignment["match_id"])
    if match:
        ctx.repo.update_match(match["match_id"], {"status": MatchStatus.COLLECTED.value, "updated_at": now})
        ctx.matcher.sync_parent_statuses(match["donation_id"], match["request_id"], now)
        ctx.notifier.notify(
            user_id=match["donor_id"],
            title="Donation Collected",
            message=f"Volunteer {user['name']} collected {match['allocated_quantity']} {match['category']}.",
            event_type="donation_collected",
            related_id=match["match_id"],
        )
        ctx.notifier.notify(
            user_id=match["shelter_id"],
            title="Supplies Collected for Delivery",
            message=f"{match['allocated_quantity']} {match['category']} were collected and are preparing for delivery.",
            event_type="donation_collected",
            related_id=match["match_id"],
        )

    return ok({"assignment": _enrich_authorized_assignment(ctx, updated)}, origin)


def update_delivery_status_handler(
    event: dict[str, Any], ctx: AppContext, origin: str | None, assignment_id: str
) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["volunteer"])
    assignment = ctx.repo.get_assignment_by_id(assignment_id)
    if not assignment:
        raise NotFoundError("Assignment not found")
    if assignment["volunteer_id"] != user["user_id"]:
        raise ForbiddenError("You can only update your own delivery assignments")

    payload = parse_model(event, VolunteerStatusUpdateRequest)
    target = payload.status.lower().strip()
    if target not in (DeliveryStatus.IN_TRANSIT.value, DeliveryStatus.DELIVERED.value):
        raise ValidationError("Delivery status must be 'in_transit' or 'delivered'")
    if assignment["pickup_status"] != PickupStatus.COLLECTED.value:
        raise ConflictError("Items must be marked as collected before updating delivery status")

    now = utc_now_iso()
    updates: dict[str, Any] = {"delivery_status": target}
    if payload.notes is not None:
        updates["delivery_notes"] = payload.notes
    if payload.proof_image_url is not None:
        updates["proof_image_url"] = payload.proof_image_url
    if target == DeliveryStatus.DELIVERED.value:
        updates["delivered_at"] = now

    updated = ctx.repo.update_assignment(assignment_id, updates)
    match = ctx.repo.get_match_by_id(assignment["match_id"])
    if match:
        new_match_status = (
            MatchStatus.IN_TRANSIT.value
            if target == DeliveryStatus.IN_TRANSIT.value
            else MatchStatus.DELIVERED.value
        )
        ctx.repo.update_match(match["match_id"], {"status": new_match_status, "updated_at": now})
        ctx.matcher.sync_parent_statuses(match["donation_id"], match["request_id"], now)

        if target == DeliveryStatus.IN_TRANSIT.value:
            ctx.notifier.notify(
                user_id=match["shelter_id"],
                title="Delivery In Transit",
                message=f"Volunteer {user['name']} is on the way with {match['allocated_quantity']} {match['category']}.",
                event_type="delivery_in_transit",
                related_id=match["match_id"],
            )
            ctx.notifier.notify(
                user_id=match["donor_id"],
                title="Donation In Transit",
                message=f"Your {match['allocated_quantity']} {match['category']} are currently in transit to the shelter.",
                event_type="delivery_in_transit",
                related_id=match["match_id"],
            )
        else:
            ctx.notifier.notify(
                user_id=match["shelter_id"],
                title="Delivery Arrived — Please Confirm Receipt",
                message=f"Volunteer {user['name']} delivered {match['allocated_quantity']} {match['category']}. Please confirm receipt.",
                event_type="delivery_completed",
                related_id=match["match_id"],
            )
            ctx.notifier.notify(
                user_id=match["donor_id"],
                title="Donation Delivered to Shelter",
                message=f"Your {match['allocated_quantity']} {match['category']} reached the shelter! Awaiting shelter confirmation.",
                event_type="delivery_completed",
                related_id=match["match_id"],
            )

    return ok({"assignment": _enrich_authorized_assignment(ctx, updated)}, origin)


def volunteer_stats_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    user = require_auth(event, ctx, allowed_roles=["volunteer"])
    assignments = ctx.repo.list_assignments(volunteer_id=user["user_id"], limit=200)["items"]
    completed = [a for a in assignments if a.get("delivery_status") in ("delivered", "confirmed")]
    active = [a for a in assignments if a.get("delivery_status") in ("pending", "in_transit")]
    total_units_delivered = 0
    for a in completed:
        m = ctx.repo.get_match_by_id(a["match_id"])
        if m:
            total_units_delivered += int(m.get("allocated_quantity", 0))
    return ok(
        {
            "total_assignments": len(assignments),
            "active_assignments": len(active),
            "completed_deliveries": len(completed),
            "confirmed_deliveries": sum(1 for a in assignments if a.get("delivery_status") == "confirmed"),
            "total_units_delivered": total_units_delivered,
        },
        origin,
    )
