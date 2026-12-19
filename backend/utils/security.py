"""Security projections, location parsing, and privacy helpers."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def extract_city(address: str | None, explicit_city: str | None = None) -> str:
    """Derive a clean city/area label without exposing full street address."""
    if explicit_city and explicit_city.strip():
        return explicit_city.strip()
    if not address:
        return "Local Area"
    parts = [p.strip() for p in address.split(",") if p.strip()]
    if len(parts) >= 2:
        return parts[-2] if len(parts) >= 3 else parts[-1]
    return parts[0]


def sanitize_user_self(user: dict[str, Any]) -> dict[str, Any]:
    """Return user profile safe for the authenticated owner or admin."""
    return {k: v for k, v in user.items() if k != "password_hash"}


def sanitize_user_public(user: dict[str, Any]) -> dict[str, Any]:
    """Strip private phone, email, and exact street address for public/unclaimed views."""
    return {
        "user_id": user.get("user_id"),
        "name": user.get("shelter_name") or user.get("name"),
        "role": user.get("role"),
        "city": user.get("city") or extract_city(user.get("address")),
        "verification_status": user.get("verification_status"),
        "account_status": user.get("account_status"),
    }


def sanitize_donation_public(donation: dict[str, Any]) -> dict[str, Any]:
    """Public/browseable view of a donation without exact private street address."""
    return {
        "donation_id": donation.get("donation_id"),
        "donor_id": donation.get("donor_id"),
        "category": donation.get("category"),
        "quantity": donation.get("quantity"),
        "available_quantity": donation.get("available_quantity"),
        "condition": donation.get("condition"),
        "pickup_area": donation.get("pickup_city") or extract_city(donation.get("pickup_location")),
        "image_url": donation.get("image_url"),
        "status": donation.get("status"),
        "notes": donation.get("notes"),
        "created_at": donation.get("created_at"),
        "is_demo": bool(donation.get("is_demo", False)),
    }


def sanitize_request_public(req: dict[str, Any], shelter: dict[str, Any] | None = None) -> dict[str, Any]:
    """Public/donor view of a shelter request without private contact phone or exact street address."""
    shelter_name = None
    verification_status = None
    if shelter:
        shelter_name = shelter.get("shelter_name") or shelter.get("name")
        verification_status = shelter.get("verification_status")
    return {
        "request_id": req.get("request_id"),
        "shelter_id": req.get("shelter_id"),
        "shelter_name": shelter_name or req.get("shelter_name") or "Partner Shelter",
        "shelter_verification_status": verification_status or req.get("shelter_verification_status") or "pending",
        "category": req.get("category"),
        "requested_quantity": req.get("requested_quantity"),
        "remaining_quantity": req.get("remaining_quantity"),
        "urgency": req.get("urgency"),
        "delivery_area": req.get("delivery_city") or extract_city(req.get("delivery_location")),
        "notes": req.get("notes"),
        "status": req.get("status"),
        "created_at": req.get("created_at"),
        "is_demo": bool(req.get("is_demo", False)),
    }
