"""Intelligent donation matching engine with atomic allocation and partial matching."""

from __future__ import annotations

import uuid
from typing import Any

from backend.models.domain import URGENCY_WEIGHTS, MatchStatus
from backend.services.notification_service import NotificationService
from backend.services.storage_base import StorageRepository
from backend.utils.errors import ConflictError, NotFoundError, ValidationError
from backend.utils.security import extract_city, utc_now_iso


def compute_location_score(donation: dict[str, Any], req: dict[str, Any]) -> float:
    d_city = (donation.get("pickup_city") or extract_city(donation.get("pickup_location"))).lower().strip()
    r_city = (req.get("delivery_city") or extract_city(req.get("delivery_location"))).lower().strip()
    if d_city and r_city and d_city == r_city:
        return 30.0
    d_tokens = {w.strip("., ") for w in (donation.get("pickup_location") or "").lower().split() if len(w) > 2}
    r_tokens = {w.strip("., ") for w in (req.get("delivery_location") or "").lower().split() if len(w) > 2}
    if d_tokens & r_tokens:
        return 15.0
    return 0.0


def compute_match_score(
    donation: dict[str, Any],
    req: dict[str, Any],
    shelter_verified: bool,
) -> float:
    urgency_weight = URGENCY_WEIGHTS.get(req.get("urgency", "medium"), 2)
    urgency_score = urgency_weight * 25.0
    verified_bonus = 10.0 if shelter_verified else 0.0
    location_score = compute_location_score(donation, req)
    return round(urgency_score + verified_bonus + location_score, 2)


def derive_donation_status(donation: dict[str, Any], matches: list[dict[str, Any]]) -> tuple[str, bool]:
    if donation.get("status") == "Cancelled":
        return "Cancelled", False
    active = [m for m in matches if m.get("status") != MatchStatus.CANCELLED.value]
    avail = int(donation.get("available_quantity", 0))
    total = int(donation.get("quantity", 0))
    if not active and avail == total:
        return MatchStatus.PENDING.value, False
    if avail == 0 and active and all(m.get("status") == MatchStatus.DELIVERED.value for m in active):
        all_confirmed = all(bool(m.get("shelter_confirmed")) for m in active)
        return MatchStatus.DELIVERED.value, all_confirmed
    priority = [
        MatchStatus.IN_TRANSIT.value,
        MatchStatus.COLLECTED.value,
        MatchStatus.PICKUP_ASSIGNED.value,
        MatchStatus.MATCHED.value,
        MatchStatus.DELIVERED.value,
    ]
    statuses = {m.get("status") for m in active}
    for st in priority:
        if st in statuses:
            return st, False
    return MatchStatus.MATCHED.value, False


def derive_request_status(req: dict[str, Any], matches: list[dict[str, Any]]) -> str:
    if req.get("status") == "Cancelled":
        return "Cancelled"
    active = [m for m in matches if m.get("status") != MatchStatus.CANCELLED.value]
    rem = int(req.get("remaining_quantity", 0))
    req_qty = int(req.get("requested_quantity", 0))
    if not active and rem == req_qty:
        return "Pending"
    if rem == 0 and active and all(m.get("status") == MatchStatus.DELIVERED.value for m in active):
        return "Delivered"
    if rem == 0:
        return "Matched"
    return "Partially Fulfilled"


class MatchingService:
    def __init__(self, repo: StorageRepository, notifier: NotificationService):
        self.repo = repo
        self.notifier = notifier

    def sync_parent_statuses(self, donation_id: str, request_id: str, now_iso: str | None = None) -> None:
        now = now_iso or utc_now_iso()
        donation = self.repo.get_donation_by_id(donation_id)
        if donation:
            d_matches = self.repo.list_matches(donation_id=donation_id, limit=100)["items"]
            new_d_status, is_completed = derive_donation_status(donation, d_matches)
            self.repo.update_donation(
                donation_id,
                {"status": new_d_status, "is_completed": is_completed, "updated_at": now},
            )

        req = self.repo.get_request_by_id(request_id)
        if req:
            r_matches = self.repo.list_matches(request_id=request_id, limit=100)["items"]
            new_r_status = derive_request_status(req, r_matches)
            self.repo.update_request(
                request_id,
                {"status": new_r_status, "updated_at": now},
            )

    def _execute_allocation(
        self,
        donation: dict[str, Any],
        req: dict[str, Any],
        alloc_qty: int,
        shelter_verified: bool,
        notify: bool = True,
    ) -> dict[str, Any]:
        now = utc_now_iso()
        new_avail = int(donation["available_quantity"]) - alloc_qty
        new_rem = int(req["remaining_quantity"]) - alloc_qty
        new_donation_status = MatchStatus.MATCHED.value
        new_request_status = "Matched" if new_rem == 0 else "Partially Fulfilled"

        score = compute_match_score(donation, req, shelter_verified)
        match_record = {
            "match_id": f"mch_{uuid.uuid4().hex[:12]}",
            "donation_id": donation["donation_id"],
            "request_id": req["request_id"],
            "donor_id": donation["donor_id"],
            "shelter_id": req["shelter_id"],
            "category": donation["category"],
            "allocated_quantity": alloc_qty,
            "status": MatchStatus.MATCHED.value,
            "shelter_confirmed": False,
            "match_score": score,
            "is_demo": bool(donation.get("is_demo") or req.get("is_demo")),
            "created_at": now,
            "updated_at": now,
        }

        created_match = self.repo.allocate_match_atomic(
            donation_id=donation["donation_id"],
            request_id=req["request_id"],
            allocated_quantity=alloc_qty,
            match_record=match_record,
            new_donation_status=new_donation_status,
            new_request_status=new_request_status,
            now_iso=now,
        )

        # Synchronize aggregate parent status cleanly when existing matches are already further along
        self.sync_parent_statuses(donation["donation_id"], req["request_id"], now)

        if notify:
            shelter_label = req.get("shelter_name") or "Partner Shelter"
            self.notifier.notify(
                user_id=donation["donor_id"],
                title="Donation Matched!",
                message=(
                    f"{alloc_qty} {donation['category']} from your donation matched with "
                    f"{shelter_label}. A volunteer will claim the pickup soon."
                ),
                event_type="donation_matched",
                related_id=created_match["match_id"],
            )
            self.notifier.notify(
                user_id=req["shelter_id"],
                title="Incoming Winter Supplies Matched",
                message=(
                    f"{alloc_qty} {req['category']} have been allocated to your request "
                    f"(remaining needed: {new_rem})."
                ),
                event_type="request_matched",
                related_id=created_match["match_id"],
            )

        return created_match

    def allocate_specific(
        self,
        donation_id: str,
        request_id: str,
        requested_alloc: int | None = None,
    ) -> dict[str, Any]:
        donation = self.repo.get_donation_by_id(donation_id)
        if not donation:
            raise NotFoundError("Donation not found")
        req = self.repo.get_request_by_id(request_id)
        if not req:
            raise NotFoundError("Shelter request not found")

        if donation.get("status") in ("Cancelled", "Delivered"):
            raise ValidationError("Donation is not eligible for matching")
        if req.get("status") in ("Cancelled", "Delivered", "Fulfilled"):
            raise ValidationError("Shelter request is not open for matching")
        if donation["category"] != req["category"]:
            raise ValidationError(
                f"Category mismatch: donation is {donation['category']} but request needs {req['category']}"
            )

        avail = int(donation.get("available_quantity", 0))
        rem = int(req.get("remaining_quantity", 0))
        if avail <= 0:
            raise ValidationError("Donation has zero available quantity")
        if rem <= 0:
            raise ValidationError("Shelter request is already fully allocated")

        max_alloc = min(avail, rem)
        alloc_qty = max_alloc if requested_alloc is None else int(requested_alloc)
        if alloc_qty <= 0 or alloc_qty > max_alloc:
            raise ValidationError(f"Requested allocation must be between 1 and {max_alloc}")

        shelter = self.repo.get_user_by_id(req["shelter_id"])
        shelter_verified = bool(shelter and shelter.get("verification_status") == "verified")
        return self._execute_allocation(donation, req, alloc_qty, shelter_verified)

    def run_matching(
        self,
        category: str | None = None,
        request_id: str | None = None,
        donation_id: str | None = None,
    ) -> dict[str, Any]:
        open_requests = self.repo.list_requests(
            category=category, only_open=True, limit=200
        )["items"]
        if request_id:
            open_requests = [r for r in open_requests if r["request_id"] == request_id]

        open_donations = self.repo.list_donations(
            category=category, only_available=True, limit=200
        )["items"]
        if donation_id:
            open_donations = [d for d in open_donations if d["donation_id"] == donation_id]

        if not open_requests or not open_donations:
            return {"matches_created": 0, "total_units_allocated": 0, "matches": []}

        # Cache shelter verification status for priority ranking
        shelter_verified_map: dict[str, bool] = {}
        for req in open_requests:
            sid = req["shelter_id"]
            if sid not in shelter_verified_map:
                su = self.repo.get_user_by_id(sid)
                shelter_verified_map[sid] = bool(su and su.get("verification_status") == "verified")

        # Sort requests: highest urgency first, verified shelters prioritized, oldest request FIFO
        open_requests.sort(
            key=lambda r: (
                -URGENCY_WEIGHTS.get(r.get("urgency", "medium"), 2),
                -(1 if shelter_verified_map.get(r["shelter_id"]) else 0),
                str(r.get("created_at", "")),
            )
        )

        # Track remaining live quantities in memory and reload on conflict
        donation_map = {d["donation_id"]: dict(d) for d in open_donations}
        created_matches: list[dict[str, Any]] = []
        total_units = 0

        for req in open_requests:
            rem_qty = int(req.get("remaining_quantity", 0))
            if rem_qty <= 0:
                continue
            verified = shelter_verified_map.get(req["shelter_id"], False)

            candidates = [
                d
                for d in donation_map.values()
                if d["category"] == req["category"] and int(d.get("available_quantity", 0)) > 0
            ]
            candidates.sort(
                key=lambda d: (
                    -compute_location_score(d, req),
                    str(d.get("created_at", "")),
                )
            )

            for don in candidates:
                if rem_qty <= 0:
                    break
                avail_qty = int(don.get("available_quantity", 0))
                if avail_qty <= 0:
                    continue
                alloc_qty = min(avail_qty, rem_qty)
                try:
                    match_rec = self._execute_allocation(don, req, alloc_qty, verified)
                    don["available_quantity"] = avail_qty - alloc_qty
                    rem_qty -= alloc_qty
                    req["remaining_quantity"] = rem_qty
                    created_matches.append(match_rec)
                    total_units += alloc_qty
                except ConflictError:
                    # Refresh donation/request from storage if concurrent request altered quantities
                    refreshed_d = self.repo.get_donation_by_id(don["donation_id"])
                    if refreshed_d:
                        donation_map[don["donation_id"]] = refreshed_d
                    refreshed_r = self.repo.get_request_by_id(req["request_id"])
                    if refreshed_r:
                        rem_qty = int(refreshed_r.get("remaining_quantity", 0))
                        req["remaining_quantity"] = rem_qty

        return {
            "matches_created": len(created_matches),
            "total_units_allocated": total_units,
            "matches": created_matches,
        }
