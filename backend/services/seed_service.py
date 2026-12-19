"""Idempotent demo data seeder for local hackathon evaluation."""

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
            "available_quantity": 0,
            "condition": "New",
            "pickup_location": "428 Pinecrest Ave, Denver, CO",
            "pickup_city": "Denver",
            "notes": "Thermal fleece blankets in sealed boxes.",
            "image_url": None,
            "status": "Delivered",
            "is_completed": True,
            "is_demo": True,
            "created_at": _iso_days_ago(65),
        },
        {
            "donation_id": "don_demo_002",
            "donor_id": "usr_demo_donor2",
            "category": "Jackets",
            "quantity": 18,
            "available_quantity": 0,
            "condition": "Like New",
            "pickup_location": "910 Pearl St, Boulder, CO",
            "pickup_city": "Boulder",
            "notes": "Insulated adult winter parkas, sizes M-XL.",
            "image_url": None,
            "status": "Delivered",
            "is_completed": True,
            "is_demo": True,
            "created_at": _iso_days_ago(40),
        },
        {
            "donation_id": "don_demo_003",
            "donor_id": "usr_demo_donor1",
            "category": "Sweaters",
            "quantity": 20,
            "available_quantity": 5,
            "condition": "Gently Used",
            "pickup_location": "428 Pinecrest Ave, Denver, CO",
            "pickup_city": "Denver",
            "notes": "Clean wool and knit sweaters sorted by size.",
            "image_url": None,
            "status": "Matched",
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
            "available_quantity": 12,
            "condition": "New",
            "pickup_location": "428 Pinecrest Ave, Denver, CO",
            "pickup_city": "Denver",
            "notes": "Wool socks and emergency hand warmers.",
            "image_url": None,
            "status": "Pickup Assigned",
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
            "remaining_quantity": 0,
            "urgency": "high",
            "delivery_location": "742 Aurora Blvd, Denver, CO",
            "delivery_city": "Denver",
            "contact_name": "Elena Martinez",
            "contact_phone": "+1-555-0210",
            "notes": "Needed for overnight winter warming beds.",
            "status": "Delivered",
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
            "remaining_quantity": 0,
            "urgency": "critical",
            "delivery_location": "742 Aurora Blvd, Denver, CO",
            "delivery_city": "Denver",
            "contact_name": "Elena Martinez",
            "contact_phone": "+1-555-0210",
            "notes": "Emergency cold snap outreach jackets.",
            "status": "Delivered",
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
            "remaining_quantity": 0,
            "urgency": "medium",
            "delivery_location": "742 Aurora Blvd, Denver, CO",
            "delivery_city": "Denver",
            "contact_name": "Elena Martinez",
            "contact_phone": "+1-555-0210",
            "notes": "Adult sweaters for daytime center guests.",
            "status": "Matched",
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
            "remaining_quantity": 0,
            "urgency": "high",
            "delivery_location": "215 Canyon Rd, Boulder, CO",
            "delivery_city": "Boulder",
            "contact_name": "Marcus Vance",
            "contact_phone": "+1-555-0266",
            "notes": "Warm wool socks for mobile street outreach.",
            "status": "Matched",
            "is_demo": True,
            "created_at": _iso_days_ago(6),
        },
    ]
    for r in demo_requests:
        repo.create_request(r)

    # Create demo matches directly via SQL/repo using match records (donations/requests already reflect quantities)
    # Use allocate_match_atomic? Since demo quantities are already set above, insert directly via internal conn or create with full qty then allocate.
    # Let's insert via create_notification + direct matches by resetting remaining/available or using SQL helper cleanly:
    # Actually let's check: LocalSQLiteRepository creates tables, and we can add a clean seed helper or allocate cleanly!
    # Even cleaner: let's insert demo matches and assignments with exact historical timestamps using allocate_match_atomic on initial full qty OR a clean method.
    # Wait: let's add a `seed_match_and_assignment` or allocate properly! Actually for `don_demo_001` (delivered 65d ago), inserting directly into matches & assignments preserves historical timestamps (`_iso_days_ago(60)`), which makes Monthly Donation Trends charts realistic across months!
    if hasattr(repo, "_connect"):
        conn = repo._connect()
        try:
            conn.executemany(
                """
                INSERT INTO matches (
                    match_id, donation_id, request_id, donor_id, shelter_id, volunteer_id,
                    category, allocated_quantity, status, shelter_confirmed, confirmed_at,
                    match_score, is_demo, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        "mch_demo_001",
                        "don_demo_001",
                        "req_demo_001",
                        "usr_demo_donor1",
                        "usr_demo_shelter1",
                        "usr_demo_vol1",
                        "Blankets",
                        25,
                        "Delivered",
                        1,
                        _iso_days_ago(62),
                        115.0,
                        1,
                        _iso_days_ago(64),
                        _iso_days_ago(62),
                    ),
                    (
                        "mch_demo_002",
                        "don_demo_002",
                        "req_demo_002",
                        "usr_demo_donor2",
                        "usr_demo_shelter1",
                        "usr_demo_vol1",
                        "Jackets",
                        18,
                        "Delivered",
                        1,
                        _iso_days_ago(37),
                        110.0,
                        1,
                        _iso_days_ago(39),
                        _iso_days_ago(37),
                    ),
                    (
                        "mch_demo_003",
                        "don_demo_003",
                        "req_demo_003",
                        "usr_demo_donor1",
                        "usr_demo_shelter1",
                        None,
                        "Sweaters",
                        15,
                        "Matched",
                        0,
                        None,
                        90.0,
                        1,
                        _iso_days_ago(13),
                        _iso_days_ago(13),
                    ),
                    (
                        "mch_demo_004",
                        "don_demo_005",
                        "req_demo_005",
                        "usr_demo_donor1",
                        "usr_demo_shelter2",
                        "usr_demo_vol1",
                        "Other winter essentials",
                        12,
                        "Pickup Assigned",
                        0,
                        None,
                        75.0,
                        1,
                        _iso_days_ago(4),
                        _iso_days_ago(4),
                    ),
                ],
            )
            conn.executemany(
                """
                INSERT INTO volunteer_assignments (
                    assignment_id, volunteer_id, match_id, pickup_status, delivery_status,
                    proof_image_url, delivery_notes, is_demo, assigned_at,
                    collected_at, delivered_at, completed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        "asg_demo_001",
                        "usr_demo_vol1",
                        "mch_demo_001",
                        "collected",
                        "confirmed",
                        None,
                        "Delivered 25 thermal blankets to side loading bay.",
                        1,
                        _iso_days_ago(63),
                        _iso_days_ago(63),
                        _iso_days_ago(62),
                        _iso_days_ago(62),
                    ),
                    (
                        "asg_demo_002",
                        "usr_demo_vol1",
                        "mch_demo_002",
                        "collected",
                        "confirmed",
                        None,
                        "Received by Elena Martinez at front reception.",
                        1,
                        _iso_days_ago(38),
                        _iso_days_ago(38),
                        _iso_days_ago(37),
                        _iso_days_ago(37),
                    ),
                    (
                        "asg_demo_003",
                        "usr_demo_vol1",
                        "mch_demo_004",
                        "assigned",
                        "pending",
                        None,
                        "Scheduled pickup for wool socks and warmers.",
                        1,
                        _iso_days_ago(4),
                        None,
                        None,
                        None,
                    ),
                ],
            )
            conn.commit()
        finally:
            conn.close()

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
