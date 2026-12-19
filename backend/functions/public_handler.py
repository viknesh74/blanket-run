"""Public endpoints for health checks, live platform impact stats, and contact form."""

from __future__ import annotations

import uuid
from collections import defaultdict
from typing import Any

from backend.functions.context import AppContext, parse_model
from backend.models.domain import ContactMessageRequest, ItemCategory
from backend.utils.responses import created, ok
from backend.utils.security import utc_now_iso


def compute_platform_analytics(ctx: AppContext) -> dict[str, Any]:
    donations = ctx.repo.list_donations(limit=1000)["items"]
    requests = ctx.repo.list_requests(limit=1000)["items"]
    matches = ctx.repo.list_matches(limit=1000)["items"]
    users = ctx.repo.list_users(limit=1000)["items"]
    assignments = ctx.repo.list_assignments(limit=1000)["items"]

    active_donations = [d for d in donations if d.get("status") != "Cancelled"]
    active_requests = [r for r in requests if r.get("status") != "Cancelled"]

    total_items_pledged = sum(int(d.get("quantity", 0)) for d in active_donations)
    total_blankets = sum(
        int(d.get("quantity", 0)) for d in active_donations if d.get("category") == ItemCategory.BLANKETS.value
    )
    total_jackets = sum(
        int(d.get("quantity", 0)) for d in active_donations if d.get("category") == ItemCategory.JACKETS.value
    )
    total_delivered_units = sum(
        int(m.get("allocated_quantity", 0)) for m in matches if m.get("status") == "Delivered"
    )
    completed_deliveries = sum(1 for m in matches if m.get("status") == "Delivered")

    fulfilled_requests = sum(
        1 for r in active_requests if int(r.get("remaining_quantity", 0)) == 0 or r.get("status") in ("Delivered", "Fulfilled")
    )
    pending_requests = sum(
        1 for r in active_requests if int(r.get("remaining_quantity", 0)) > 0
    )

    shelters = [u for u in users if u.get("role") == "shelter"]
    verified_shelters = sum(1 for s in shelters if s.get("verification_status") == "verified")
    pending_shelters = sum(1 for s in shelters if s.get("verification_status") == "pending")
    active_volunteers = sum(
        1 for u in users if u.get("role") == "volunteer" and u.get("account_status") == "active"
    )
    total_donors = sum(1 for u in users if u.get("role") == "donor" and u.get("account_status") == "active")

    # Category distribution
    cat_counts: dict[str, dict[str, int]] = {
        c.value: {"category": c.value, "donated": 0, "requested": 0}
        for c in ItemCategory
    }
    for d in active_donations:
        cat = d.get("category")
        if cat in cat_counts:
            cat_counts[cat]["donated"] += int(d.get("quantity", 0))
    for r in active_requests:
        cat = r.get("category")
        if cat in cat_counts:
            cat_counts[cat]["requested"] += int(r.get("requested_quantity", 0))

    # Monthly trend from actual records
    monthly: dict[str, dict[str, Any]] = defaultdict(lambda: {"month": "", "donated": 0, "delivered": 0, "requests": 0})
    for d in active_donations:
        ym = str(d.get("created_at", ""))[:7]
        if ym:
            monthly[ym]["month"] = ym
            monthly[ym]["donated"] += int(d.get("quantity", 0))
    for m in matches:
        if m.get("status") == "Delivered":
            ym = str(m.get("confirmed_at") or m.get("updated_at") or m.get("created_at", ""))[:7]
            if ym:
                monthly[ym]["month"] = ym
                monthly[ym]["delivered"] += int(m.get("allocated_quantity", 0))
    for r in active_requests:
        ym = str(r.get("created_at", ""))[:7]
        if ym:
            monthly[ym]["month"] = ym
            monthly[ym]["requests"] += int(r.get("requested_quantity", 0))

    monthly_trends = [monthly[k] for k in sorted(monthly.keys())]
    has_demo_data = any(bool(d.get("is_demo")) for d in donations) or any(bool(r.get("is_demo")) for r in requests)

    return {
        "summary": {
            "total_donations": len(active_donations),
            "total_items_pledged": total_items_pledged,
            "total_blankets_collected": total_blankets,
            "total_jackets_collected": total_jackets,
            "total_delivered_units": total_delivered_units,
            "total_shelter_requests": len(active_requests),
            "fulfilled_requests": fulfilled_requests,
            "pending_requests": pending_requests,
            "verified_shelters": verified_shelters,
            "pending_shelters": pending_shelters,
            "active_volunteers": active_volunteers,
            "total_donors": total_donors,
            "completed_deliveries": completed_deliveries,
            "active_assignments": sum(
                1 for a in assignments if a.get("delivery_status") not in ("confirmed", "cancelled")
            ),
        },
        "category_distribution": list(cat_counts.values()),
        "monthly_trends": monthly_trends,
        "has_demo_data": has_demo_data,
    }


def health_handler(_event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    return ok(
        {
            "status": "healthy",
            "service": "blanket-run-api",
            "storage_backend": ctx.settings.storage_backend,
            "auth_mode": ctx.settings.auth_mode,
        },
        origin,
    )


def public_stats_handler(_event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    return ok(compute_platform_analytics(ctx), origin)


def contact_submit_handler(event: dict[str, Any], ctx: AppContext, origin: str | None) -> dict[str, Any]:
    payload = parse_model(event, ContactMessageRequest)
    msg = ctx.repo.create_contact_message(
        {
            "message_id": f"msg_{uuid.uuid4().hex[:12]}",
            "name": payload.name,
            "email": payload.email,
            "subject": payload.subject,
            "message": payload.message,
            "status": "new",
            "created_at": utc_now_iso(),
        }
    )
    ctx.notifier.notify_role(
        role="admin",
        title="New Contact Inquiry",
        message=f"{payload.name} sent a message: {payload.subject}",
        event_type="contact_message",
        related_id=msg["message_id"],
    )
    return created({"message": msg}, origin)
