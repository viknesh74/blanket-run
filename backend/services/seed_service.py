"""Idempotent demo data seeder compatible with both Local SQLite and AWS DynamoDB."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from backend.services.auth_service import hash_password
from backend.services.storage_base import StorageRepository


def _iso_days_ago(days: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


def seed_demo_data_if_empty(repo: StorageRepository) -> bool:
    """Populate realistic sample records only when the database is completely empty."""
    existing = repo.list_users(limit=1)
    if existing["total"] > 0:
        return False

    demo_users = [
        {
            "user_id": "usr_demo_admin",
            "email": "admin@blanketrun.org",
            "name": "Aarav Sharma",
            "role": "admin",
            "phone": "+1-555-0100",
            "address": "100 Civic Center Plaza, Denver, CO",
            "city": "Denver",
            "account_status": "active",
            "password_hash": hash_password("AdminWarmth2026!"),
            "is_demo": True,
            "created_at": _iso_days_ago(95),
        },
        {
            "user_id": "usr_demo_donor1",
            "email": "donor@blanketrun.org",
            "name": "Maya Lin",
            "role": "donor",
            "phone": "+1-555-0142",
            "address": "428 Pinecrest Ave, Denver, CO",
            "city": "Denver",
            "account_status": "active",
            "password_hash": hash_password("Warmth2026!"),
            "is_demo": True,
            "created_at": _iso_days_ago(80),
        },
        {
            "user_id": "usr_demo_donor2",
            "email": "daniel.donor@blanketrun.org",
            "name": "Daniel Brooks",
            "role": "donor",
            "phone": "+1-555-0188",
            "address": "910 Pearl St, Boulder, CO",
            "city": "Boulder",
            "account_status": "active",
            "password_hash": hash_password("Warmth2026!"),
            "is_demo": True,
            "created_at": _iso_days_ago(60),
        },
        {
            "user_id": "usr_demo_shelter1",
            "email": "shelter@blanketrun.org",
            "name": "Elena Martinez",
            "role": "shelter",
            "shelter_name": "Haven Hope Winter Shelter",
            "registration_number": "NGO-CO-88412",
            "verification_status": "verified",
            "phone": "+1-555-0210",
            "address": "742 Aurora Blvd, Denver, CO",
            "city": "Denver",
            "account_status": "active",
            "password_hash": hash_password("Warmth2026!"),
            "is_demo": True,
            "created_at": _iso_days_ago(85),
        },
        {
            "user_id": "usr_demo_shelter2",
            "email": "outreach@blanketrun.org",
            "name": "Marcus Vance",
            "role": "shelter",
            "shelter_name": "Front Range Community Outreach",
            "registration_number": "NGO-CO-90315",
            "verification_status": "pending",
            "phone": "+1-555-0266",
            "address": "215 Canyon Rd, Boulder, CO",
            "city": "Boulder",
            "account_status": "active",
            "password_hash": hash_password("Warmth2026!"),
            "is_demo": True,
            "created_at": _iso_days_ago(10),
        },
        {
            "user_id": "usr_demo_vol1",
            "email": "volunteer@blanketrun.org",
            "name": "Jordan Patel",
            "role": "volunteer",
            "phone": "+1-555-0399",
            "address": "330 Blake St, Denver, CO",
            "city": "Denver",
            "vehicle_type": "Midsize SUV",
            "availability": "Weekdays evenings & Weekends",
            "account_status": "active",
            "password_hash": hash_password("Warmth2026!"),
            "is_demo": True,
            "created_at": _iso_days_ago(75),
        },
    ]
    for u in demo_users:
        repo.create_user(u)

    demo_donations = [
        {
            "donation_id": "don_demo_001",
            "donor_id": "usr_demo_donor1",
            "category": "Blankets",
            "quantity": 25,
            "available_quantity": 25,
            "condition": "New",
            "pickup_location": "428 Pinecrest Ave, Denver, CO",
            "pickup_city": "Denver",
            "notes": "Thermal fleece blankets in sealed boxes.",
            "image_url": None,
            "status": "Pending",
            "is_completed": False,
            "is_demo": True,
            "created_at": _iso_days_ago(65),
        },
        {
            "donation_id": "don_demo_002",
            "donor_id": "usr_demo_donor2",
            "category": "Jackets",
            "quantity": 18,
            "available_quantity": 18,
            "condition": "Like New",
            "pickup_location": "910 Pearl St, Boulder, CO",
            "pickup_city": "Boulder",
            "notes": "Insulated adult winter parkas, sizes M-XL.",
            "image_url": None,
            "status": "Pending",
            "is_completed": False,
            "is_demo": True,
            "created_at": _iso_days_ago(40),
        },
        {
            "donation_id": "don_demo_003",
            "donor_id": "usr_demo_donor1",
            "category": "Sweaters",
            "quantity": 20,
            "available_quantity": 20,
            "condition": "Gently Used",
            "pickup_location": "428 Pinecrest Ave, Denver, CO",
            "pickup_city": "Denver",
            "notes": "Clean wool and knit sweaters sorted by size.",
            "image_url": None,
            "status": "Pending",
            "is_completed": False,
            "is_demo": True,
            "created_at": _iso_days_ago(14),
        },
        {
            "donation_id": "don_demo_004",
            "donor_id": "usr_demo_donor2",
            "category": "Winter clothing",
            "quantity": 30,
            "available_quantity": 30,
            "condition": "New",
            "pickup_location": "910 Pearl St, Boulder, CO",
            "pickup_city": "Boulder",
            "notes": "Thermal base layers, gloves, and winter caps.",
            "image_url": None,
            "status": "Pending",
            "is_completed": False,
            "is_demo": True,
            "created_at": _iso_days_ago(3),
        },
        {
            "donation_id": "don_demo_005",
            "donor_id": "usr_demo_donor1",
            "category": "Other winter essentials",
            "quantity": 24,
            "available_quantity": 24,
            "condition": "New",
            "pickup_location": "428 Pinecrest Ave, Denver, CO",
            "pickup_city": "Denver",
            "notes": "Wool socks and emergency hand warmers.",
            "image_url": None,
            "status": "Pending",
            "is_completed": False,
            "is_demo": True,
            "created_at": _iso_days_ago(5),
        },
    ]
    for d in demo_donations:
        repo.create_donation(d)

    demo_requests = [
        {
            "request_id": "req_demo_001",
            "shelter_id": "usr_demo_shelter1",
            "shelter_name": "Haven Hope Winter Shelter",
            "shelter_verification_status": "verified",
            "category": "Blankets",
            "requested_quantity": 25,
            "remaining_quantity": 25,
            "urgency": "high",
            "delivery_location": "742 Aurora Blvd, Denver, CO",
            "delivery_city": "Denver",
            "contact_name": "Elena Martinez",
            "contact_phone": "+1-555-0210",
            "notes": "Needed for overnight winter warming beds.",
            "status": "Pending",
            "is_demo": True,
            "created_at": _iso_days_ago(68),
        },
        {
            "request_id": "req_demo_002",
            "shelter_id": "usr_demo_shelter1",
            "shelter_name": "Haven Hope Winter Shelter",
            "shelter_verification_status": "verified",
            "category": "Jackets",
            "requested_quantity": 18,
            "remaining_quantity": 18,
            "urgency": "critical",
            "delivery_location": "742 Aurora Blvd, Denver, CO",
            "delivery_city": "Denver",
            "contact_name": "Elena Martinez",
            "contact_phone": "+1-555-0210",
            "notes": "Emergency cold snap outreach jackets.",
            "status": "Pending",
            "is_demo": True,
            "created_at": _iso_days_ago(42),
        },
        {
            "request_id": "req_demo_003",
            "shelter_id": "usr_demo_shelter1",
            "shelter_name": "Haven Hope Winter Shelter",
            "shelter_verification_status": "verified",
            "category": "Sweaters",
            "requested_quantity": 15,
            "remaining_quantity": 15,
            "urgency": "medium",
            "delivery_location": "742 Aurora Blvd, Denver, CO",
            "delivery_city": "Denver",
            "contact_name": "Elena Martinez",
            "contact_phone": "+1-555-0210",
            "notes": "Adult sweaters for daytime center guests.",
            "status": "Pending",
            "is_demo": True,
            "created_at": _iso_days_ago(15),
        },
        {
            "request_id": "req_demo_004",
            "shelter_id": "usr_demo_shelter1",
            "shelter_name": "Haven Hope Winter Shelter",
            "shelter_verification_status": "verified",
            "category": "Blankets",
            "requested_quantity": 40,
            "remaining_quantity": 40,
            "urgency": "critical",
            "delivery_location": "742 Aurora Blvd, Denver, CO",
            "delivery_city": "Denver",
            "contact_name": "Elena Martinez",
            "contact_phone": "+1-555-0210",
            "notes": "Urgent winter storm overflow blanket supply.",
            "status": "Pending",
            "is_demo": True,
            "created_at": _iso_days_ago(2),
        },
        {
            "request_id": "req_demo_005",
            "shelter_id": "usr_demo_shelter2",
            "shelter_name": "Front Range Community Outreach",
            "shelter_verification_status": "pending",
            "category": "Other winter essentials",
            "requested_quantity": 12,
            "remaining_quantity": 12,
            "urgency": "high",
            "delivery_location": "215 Canyon Rd, Boulder, CO",
            "delivery_city": "Boulder",
            "contact_name": "Marcus Vance",
            "contact_phone": "+1-555-0266",
            "notes": "Warm wool socks for mobile street outreach.",
            "status": "Pending",
            "is_demo": True,
            "created_at": _iso_days_ago(6),
        },
    ]
    for r in demo_requests:
        repo.create_request(r)

    # Execute matches and assignments via repository primitives so both SQLite and DynamoDB stay consistent
    repo.allocate_match_atomic(
        donation_id="don_demo_001",
        request_id="req_demo_001",
        allocated_quantity=25,
        match_record={
            "match_id": "mch_demo_001",
            "donation_id": "don_demo_001",
            "request_id": "req_demo_001",
            "donor_id": "usr_demo_donor1",
            "shelter_id": "usr_demo_shelter1",
            "category": "Blankets",
            "allocated_quantity": 25,
            "status": "Matched",
            "shelter_confirmed": False,
            "match_score": 115.0,
            "is_demo": True,
            "created_at": _iso_days_ago(64),
        },
        new_donation_status="Matched",
        new_request_status="Matched",
        now_iso=_iso_days_ago(64),
    )
    repo.claim_match_atomic(
        match_id="mch_demo_001",
        volunteer_id="usr_demo_vol1",
        assignment_record={
            "assignment_id": "asg_demo_001",
            "volunteer_id": "usr_demo_vol1",
            "match_id": "mch_demo_001",
            "pickup_status": "assigned",
            "delivery_status": "pending",
            "proof_image_url": None,
            "delivery_notes": "Delivered 25 thermal blankets to side loading bay.",
            "is_demo": True,
            "assigned_at": _iso_days_ago(63),
        },
        now_iso=_iso_days_ago(63),
    )
    repo.update_assignment(
        "asg_demo_001",
        {
            "pickup_status": "collected",
            "delivery_status": "confirmed",
            "collected_at": _iso_days_ago(63),
            "delivered_at": _iso_days_ago(62),
            "completed_at": _iso_days_ago(62),
        },
    )
    repo.update_match(
        "mch_demo_001",
        {
            "status": "Delivered",
            "shelter_confirmed": True,
            "confirmed_at": _iso_days_ago(62),
            "updated_at": _iso_days_ago(62),
        },
    )
    repo.update_donation("don_demo_001", {"status": "Delivered", "is_completed": True})
    repo.update_request("req_demo_001", {"status": "Delivered"})

    repo.allocate_match_atomic(
        donation_id="don_demo_002",
        request_id="req_demo_002",
        allocated_quantity=18,
        match_record={
            "match_id": "mch_demo_002",
            "donation_id": "don_demo_002",
            "request_id": "req_demo_002",
            "donor_id": "usr_demo_donor2",
            "shelter_id": "usr_demo_shelter1",
            "category": "Jackets",
            "allocated_quantity": 18,
            "status": "Matched",
            "shelter_confirmed": False,
            "match_score": 110.0,
            "is_demo": True,
            "created_at": _iso_days_ago(39),
        },
        new_donation_status="Matched",
        new_request_status="Matched",
        now_iso=_iso_days_ago(39),
    )
    repo.claim_match_atomic(
        match_id="mch_demo_002",
        volunteer_id="usr_demo_vol1",
        assignment_record={
            "assignment_id": "asg_demo_002",
            "volunteer_id": "usr_demo_vol1",
            "match_id": "mch_demo_002",
            "pickup_status": "assigned",
            "delivery_status": "pending",
            "proof_image_url": None,
            "delivery_notes": "Received by Elena Martinez at front reception.",
            "is_demo": True,
            "assigned_at": _iso_days_ago(38),
        },
        now_iso=_iso_days_ago(38),
    )
    repo.update_assignment(
        "asg_demo_002",
        {
            "pickup_status": "collected",
            "delivery_status": "confirmed",
            "collected_at": _iso_days_ago(38),
            "delivered_at": _iso_days_ago(37),
            "completed_at": _iso_days_ago(37),
        },
    )
    repo.update_match(
        "mch_demo_002",
        {
            "status": "Delivered",
            "shelter_confirmed": True,
            "confirmed_at": _iso_days_ago(37),
            "updated_at": _iso_days_ago(37),
        },
    )
    repo.update_donation("don_demo_002", {"status": "Delivered", "is_completed": True})
    repo.update_request("req_demo_002", {"status": "Delivered"})

    repo.allocate_match_atomic(
        donation_id="don_demo_003",
        request_id="req_demo_003",
        allocated_quantity=15,
        match_record={
            "match_id": "mch_demo_003",
            "donation_id": "don_demo_003",
            "request_id": "req_demo_003",
            "donor_id": "usr_demo_donor1",
            "shelter_id": "usr_demo_shelter1",
            "category": "Sweaters",
            "allocated_quantity": 15,
            "status": "Matched",
            "shelter_confirmed": False,
            "match_score": 90.0,
            "is_demo": True,
            "created_at": _iso_days_ago(13),
        },
        new_donation_status="Matched",
        new_request_status="Matched",
        now_iso=_iso_days_ago(13),
    )

    repo.allocate_match_atomic(
        donation_id="don_demo_005",
        request_id="req_demo_005",
        allocated_quantity=12,
        match_record={
            "match_id": "mch_demo_004",
            "donation_id": "don_demo_005",
            "request_id": "req_demo_005",
            "donor_id": "usr_demo_donor1",
            "shelter_id": "usr_demo_shelter2",
            "category": "Other winter essentials",
            "allocated_quantity": 12,
            "status": "Matched",
            "shelter_confirmed": False,
            "match_score": 75.0,
            "is_demo": True,
            "created_at": _iso_days_ago(4),
        },
        new_donation_status="Matched",
        new_request_status="Matched",
        now_iso=_iso_days_ago(4),
    )
    repo.claim_match_atomic(
        match_id="mch_demo_004",
        volunteer_id="usr_demo_vol1",
        assignment_record={
            "assignment_id": "asg_demo_003",
            "volunteer_id": "usr_demo_vol1",
            "match_id": "mch_demo_004",
            "pickup_status": "assigned",
            "delivery_status": "pending",
            "proof_image_url": None,
            "delivery_notes": "Scheduled pickup for wool socks and warmers.",
            "is_demo": True,
            "assigned_at": _iso_days_ago(4),
        },
        now_iso=_iso_days_ago(4),
    )
    repo.update_donation("don_demo_005", {"status": "Pickup Assigned"})

    demo_notifications = [
        {
            "notification_id": "ntf_demo_001",
            "user_id": "usr_demo_donor1",
            "title": "Donation Matched!",
            "message": "15 Sweaters matched with Haven Hope Winter Shelter. Waiting for volunteer pickup.",
            "event_type": "donation_matched",
            "related_id": "mch_demo_003",
            "read_status": False,
            "created_at": _iso_days_ago(13),
        },
        {
            "notification_id": "ntf_demo_002",
            "user_id": "usr_demo_shelter1",
            "title": "Incoming Sweaters Matched",
            "message": "15 Sweaters from a Denver donor have been allocated to your request.",
            "event_type": "request_matched",
            "related_id": "mch_demo_003",
            "read_status": False,
            "created_at": _iso_days_ago(13),
        },
        {
            "notification_id": "ntf_demo_003",
            "user_id": "usr_demo_vol1",
            "title": "New Task Available Nearby",
            "message": "15 Sweaters in Denver are matched and ready for volunteer pickup.",
            "event_type": "task_available",
            "related_id": "mch_demo_003",
            "read_status": False,
            "created_at": _iso_days_ago(13),
        },
    ]
    for n in demo_notifications:
        repo.create_notification(n)

    return True
