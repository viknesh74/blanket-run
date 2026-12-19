"""End-to-end backend tests covering all 6 workflows, partial matching, RBAC, and validation."""

from __future__ import annotations

import base64
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.functions.context import build_context, reset_app_context
from backend.local_server import app
from backend.services.auth_service import hash_password
from backend.services.seed_service import seed_demo_data_if_empty
from backend.utils.config import Settings
from backend.utils.security import utc_now_iso


@pytest.fixture()
def client(tmp_path: Path):
    db_file = tmp_path / "test_blanket_run.db"
    upload_dir = tmp_path / "uploads"
    settings = Settings(
        app_env="test",
        storage_backend="local",
        auth_mode="local",
        notification_mode="local",
        upload_mode="local",
        aws_region="us-east-1",
        aws_endpoint_url=None,
        dynamodb_table_prefix="test",
        cognito_user_pool_id="",
        cognito_app_client_id="",
        sns_topic_arn="",
        s3_bucket_name="",
        cloudwatch_log_group="/test",
        local_db_path=str(db_file),
        local_upload_dir=str(upload_dir),
        jwt_secret="test-secret-key-for-blanket-run-pytest",
        cors_allowed_origins=["http://localhost:5173"],
        auto_seed_demo=False,
    )
    ctx = build_context(settings)
    # Seed a single admin user for admin workflow tests
    ctx.repo.create_user(
        {
            "user_id": "usr_test_admin",
            "email": "admin@test.org",
            "name": "Test Admin",
            "role": "admin",
            "phone": "+1-555-9999",
            "address": "100 Main St, Denver, CO",
            "city": "Denver",
            "account_status": "active",
            "password_hash": hash_password("AdminPass2026!"),
            "created_at": utc_now_iso(),
        }
    )
    reset_app_context(ctx)
    with TestClient(app) as tc:
        yield tc
    reset_app_context(None)


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _register(client: TestClient, email: str, role: str, **extra) -> tuple[str, dict]:
    payload = {
        "name": extra.get("name", f"User {role}"),
        "email": email,
        "password": "Password123",
        "role": role,
        "phone": extra.get("phone", "+1-555-1111"),
        "address": extra.get("address", "123 Winter Way, Denver, CO"),
        **extra,
    }
    resp = client.post("/api/auth/register", json=payload)
    assert resp.status_code == 201, resp.text
    data = resp.json()["data"]
    return data["token"], data["user"]


def test_security_and_validation_guards(client: TestClient):
    # Admin self-registration must be blocked
    resp = client.post(
        "/api/auth/register",
        json={
            "name": "Rogue Admin",
            "email": "rogue@test.org",
            "password": "Password123",
            "role": "admin",
            "phone": "+1-555-0001",
            "address": "100 Hack St, Denver, CO",
        },
    )
    assert resp.status_code == 400

    donor_token, _ = _register(client, "donor_sec@test.org", "donor")

    # Donor cannot access admin, shelter, or volunteer endpoints
    assert client.get("/api/admin/stats", headers=_auth_headers(donor_token)).status_code == 403
    assert client.get("/api/requests/my", headers=_auth_headers(donor_token)).status_code == 403
    assert client.get("/api/volunteer/tasks", headers=_auth_headers(donor_token)).status_code == 403

    # Invalid quantity rejected
    bad_don = client.post(
        "/api/donations",
        headers=_auth_headers(donor_token),
        json={
            "category": "Blankets",
            "quantity": 0,
            "condition": "New",
            "pickup_location": "123 Winter Way, Denver, CO",
        },
    )
    assert bad_don.status_code == 400

    # Invalid non-image upload rejected
    bad_img = client.post(
        "/api/uploads/image",
        headers=_auth_headers(donor_token),
        json={
            "content_type": "image/png",
            "image_data": base64.b64encode(b"not-a-real-png").decode("ascii"),
            "purpose": "donations",
        },
    )
    assert bad_img.status_code == 400


def test_full_end_to_end_workflows_and_partial_matching(client: TestClient):
    # Login admin
    admin_login = client.post(
        "/api/auth/login",
        json={"email": "admin@test.org", "password": "AdminPass2026!"},
    )
    assert admin_login.status_code == 200
    admin_token = admin_login.json()["data"]["token"]

    # Workflow 1: Donor registers & creates donation
    donor_a_token, donor_a = _register(
        client, "donor_a@test.org", "donor", name="Donor Alpha", phone="+1-555-7777"
    )
    donor_b_token, _ = _register(
        client, "donor_b@test.org", "donor", name="Donor Beta", phone="+1-555-8888"
    )

    don_a_resp = client.post(
        "/api/donations",
        headers=_auth_headers(donor_a_token),
        json={
            "category": "Blankets",
            "quantity": 15,
            "condition": "New",
            "pickup_location": "200 Oak St, Denver, CO",
            "auto_match": False,
        },
    )
    assert don_a_resp.status_code == 201
    don_a_id = don_a_resp.json()["data"]["donation"]["donation_id"]

    don_b_resp = client.post(
        "/api/donations",
        headers=_auth_headers(donor_b_token),
        json={
            "category": "Blankets",
            "quantity": 10,
            "condition": "Like New",
            "pickup_location": "300 Pine St, Denver, CO",
            "auto_match": False,
        },
    )
    assert don_b_resp.status_code == 201
    don_b_id = don_b_resp.json()["data"]["donation"]["donation_id"]

    my_dons = client.get("/api/donations/my", headers=_auth_headers(donor_a_token))
    assert my_dons.status_code == 200
    assert any(d["donation_id"] == don_a_id for d in my_dons.json()["data"]["items"])

    # Workflow 2: Shelter registers & requests 20 blankets -> appears in admin dashboard
    shelter_token, shelter = _register(
        client,
        "shelter_a@test.org",
        "shelter",
        name="Shelter Contact",
        shelter_name="Northside Warming Shelter",
        phone="+1-555-2222",
        address="500 Shelter Ave, Denver, CO",
    )
    req_resp = client.post(
        "/api/requests",
        headers=_auth_headers(shelter_token),
        json={
            "category": "Blankets",
            "requested_quantity": 20,
            "urgency": "critical",
            "delivery_location": "500 Shelter Ave, Denver, CO",
            "contact_name": "Shelter Contact",
            "contact_phone": "+1-555-2222",
            "auto_match": False,
        },
    )
    assert req_resp.status_code == 201
    req_id = req_resp.json()["data"]["request"]["request_id"]

    admin_reqs = client.get("/api/admin/requests", headers=_auth_headers(admin_token))
    assert admin_reqs.status_code == 200
    assert any(r["request_id"] == req_id for r in admin_reqs.json()["data"]["items"])

    # Verify public open requests do NOT expose private contact_phone or street address
    open_reqs = client.get("/api/requests/open").json()["data"]["items"]
    assert len(open_reqs) == 1
    assert "contact_phone" not in open_reqs[0]
    assert "500 Shelter Ave" not in str(open_reqs[0])

    # Workflow 3: Matching engine partial match (15 + 5 = 20, leaving 5 on Donor B)
    match_run = client.post(
        "/api/matches/run",
        headers=_auth_headers(admin_token),
        json={"request_id": req_id},
    )
    assert match_run.status_code == 200
    m_data = match_run.json()["data"]
    assert m_data["matches_created"] == 2
    assert m_data["total_units_allocated"] == 20

    don_a_after = client.get(f"/api/donations/{don_a_id}", headers=_auth_headers(donor_a_token)).json()["data"]["donation"]
    don_b_after = client.get(f"/api/donations/{don_b_id}", headers=_auth_headers(donor_b_token)).json()["data"]["donation"]
    req_after = client.get(f"/api/requests/{req_id}", headers=_auth_headers(shelter_token)).json()["data"]["request"]

    assert don_a_after["available_quantity"] == 0
    assert don_b_after["available_quantity"] == 5
    assert req_after["remaining_quantity"] == 0
    assert req_after["status"] == "Matched"

    # Attempt duplicate/over-allocation must fail
    over_alloc = client.post(
        "/api/matches/allocate",
        headers=_auth_headers(admin_token),
        json={"donation_id": don_b_id, "request_id": req_id, "quantity": 1},
    )
    assert over_alloc.status_code == 400

    # Workflow 4: Volunteer registers, checks privacy, claims pickup, prevents double-claim, collects, delivers
    vol1_token, _ = _register(client, "vol1@test.org", "volunteer", name="Volunteer One")
    vol2_token, _ = _register(client, "vol2@test.org", "volunteer", name="Volunteer Two")

    tasks_resp = client.get("/api/volunteer/tasks", headers=_auth_headers(vol1_token))
    assert tasks_resp.status_code == 200
    tasks = tasks_resp.json()["data"]["items"]
    assert len(tasks) == 2
    # Unclaimed tasks must NOT leak private donor/shelter phone numbers
    assert "+1-555-7777" not in str(tasks)
    assert "+1-555-2222" not in str(tasks)

    target_match_id = next(m["match_id"] for m in m_data["matches"] if m["donation_id"] == don_a_id)

    accept_1 = client.post(
        f"/api/volunteer/tasks/{target_match_id}/accept",
        headers=_auth_headers(vol1_token),
    )
    assert accept_1.status_code == 201
    assignment_id = accept_1.json()["data"]["assignment"]["assignment_id"]

    # Second volunteer cannot accept same match
    accept_2 = client.post(
        f"/api/volunteer/tasks/{target_match_id}/accept",
        headers=_auth_headers(vol2_token),
    )
    assert accept_2.status_code == 409

    # Assigned volunteer now sees authorized contact details
    my_assigns = client.get("/api/volunteer/assignments", headers=_auth_headers(vol1_token)).json()["data"]["items"]
    assert len(my_assigns) == 1
    assert my_assigns[0]["pickup_details"]["donor_phone"] == "+1-555-7777"
    assert my_assigns[0]["delivery_details"]["contact_phone"] == "+1-555-2222"

    # Upload valid PNG proof image
    valid_png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    up_resp = client.post(
        "/api/uploads/image",
        headers=_auth_headers(vol1_token),
        json={
            "content_type": "image/png",
            "image_data": base64.b64encode(valid_png).decode("ascii"),
            "purpose": "proofs",
        },
    )
    assert up_resp.status_code == 201
    proof_url = up_resp.json()["data"]["url"]
    assert client.get(proof_url).status_code == 200

    # Collect -> In Transit -> Delivered
    assert (
        client.patch(
            f"/api/volunteer/assignments/{assignment_id}/pickup",
            headers=_auth_headers(vol1_token),
            json={"status": "collected", "notes": "Picked up from porch"},
        ).status_code
        == 200
    )
    assert (
        client.patch(
            f"/api/volunteer/assignments/{assignment_id}/delivery",
            headers=_auth_headers(vol1_token),
            json={"status": "in_transit"},
        ).status_code
        == 200
    )
    assert (
        client.patch(
            f"/api/volunteer/assignments/{assignment_id}/delivery",
            headers=_auth_headers(vol1_token),
            json={"status": "delivered", "proof_image_url": proof_url},
        ).status_code
        == 200
    )

    # Workflow 5: Shelter confirms receipt -> Donation A becomes Delivered & completed
    confirm = client.post(
        f"/api/shelter/matches/{target_match_id}/confirm",
        headers=_auth_headers(shelter_token),
    )
    assert confirm.status_code == 200
    don_a_final = client.get(f"/api/donations/{don_a_id}", headers=_auth_headers(donor_a_token)).json()["data"]["donation"]
    assert don_a_final["status"] == "Delivered"
    assert don_a_final["is_completed"] is True

    # Workflow 6: Admin verifies shelter, views analytics, and suspends fraudulent account
    verify_resp = client.patch(
        f"/api/admin/users/{shelter['user_id']}",
        headers=_auth_headers(admin_token),
        json={"verification_status": "verified", "reason": "Verified 501c3 docs"},
    )
    assert verify_resp.status_code == 200
    assert verify_resp.json()["data"]["user"]["verification_status"] == "verified"

    suspend_resp = client.patch(
        f"/api/admin/users/{donor_a['user_id']}",
        headers=_auth_headers(admin_token),
        json={"account_status": "suspended", "reason": "Suspicious activity"},
    )
    assert suspend_resp.status_code == 200

    # Suspended user's active token must immediately be blocked
    blocked = client.get("/api/donations/my", headers=_auth_headers(donor_a_token))
    assert blocked.status_code == 403

    # Admin reports & public stats reflect actual DB figures
    reports = client.get("/api/admin/reports", headers=_auth_headers(admin_token)).json()["data"]
    assert reports["summary"]["completed_deliveries"] == 1
    assert reports["summary"]["verified_shelters"] == 1
    assert len(reports["audit_logs"]) >= 2


def test_matching_priority_cancellation_and_contact(client: TestClient):
    donor_token, _ = _register(client, "prio_donor@test.org", "donor", address="10 Elm St, Denver, CO")
    shelter_low_token, _ = _register(
        client, "low@test.org", "shelter", shelter_name="Low Urgency Shelter", address="20 Oak St, Boulder, CO"
    )
    shelter_crit_token, _ = _register(
        client, "crit@test.org", "shelter", shelter_name="Critical Denver Shelter", address="30 Pine St, Denver, CO"
    )

    # Low urgency request created first in Boulder
    req_low = client.post(
        "/api/requests",
        headers=_auth_headers(shelter_low_token),
        json={
            "category": "Jackets",
            "requested_quantity": 10,
            "urgency": "low",
            "delivery_location": "20 Oak St, Boulder, CO",
            "contact_name": "Low Contact",
            "contact_phone": "+1-555-3333",
            "auto_match": False,
        },
    ).json()["data"]["request"]

    # Critical urgency request created second in Denver
    req_crit = client.post(
        "/api/requests",
        headers=_auth_headers(shelter_crit_token),
        json={
            "category": "Jackets",
            "requested_quantity": 10,
            "urgency": "critical",
            "delivery_location": "30 Pine St, Denver, CO",
            "contact_name": "Crit Contact",
            "contact_phone": "+1-555-4444",
            "auto_match": False,
        },
    ).json()["data"]["request"]

    # Donor creates 10 Jackets with auto_match=True -> critical shelter must receive all 10
    don_resp = client.post(
        "/api/donations",
        headers=_auth_headers(donor_token),
        json={
            "category": "Jackets",
            "quantity": 10,
            "condition": "New",
            "pickup_location": "10 Elm St, Denver, CO",
            "auto_match": True,
        },
    )
    assert don_resp.status_code == 201
    matches = don_resp.json()["data"]["matches"]
    assert len(matches) == 1
    assert matches[0]["request_id"] == req_crit["request_id"]

    # Critical shelter request is now Matched; Low urgency still Pending
    assert (
        client.get(f"/api/requests/{req_low['request_id']}", headers=_auth_headers(shelter_low_token)).json()["data"][
            "request"
        ]["status"]
        == "Pending"
    )

    # Donor creates a pending donation and cancels it cleanly
    pend_don = client.post(
        "/api/donations",
        headers=_auth_headers(donor_token),
        json={
            "category": "Sweaters",
            "quantity": 8,
            "condition": "Good",
            "pickup_location": "10 Elm St, Denver, CO",
            "auto_match": False,
        },
    ).json()["data"]["donation"]
    cancel_resp = client.post(
        f"/api/donations/{pend_don['donation_id']}/cancel",
        headers=_auth_headers(donor_token),
    )
    assert cancel_resp.status_code == 200
    assert cancel_resp.json()["data"]["donation"]["status"] == "Cancelled"

    # Public contact submission succeeds
    contact_resp = client.post(
        "/api/public/contact",
        json={
            "name": "Community Partner",
            "email": "partner@example.org",
            "subject": "Winter Drive Partnership",
            "message": "We would like to donate 100 blankets next week.",
        },
    )
    assert contact_resp.status_code == 201


def test_demo_seed_notifications_profile_and_admin_assign(tmp_path: Path):
    settings = Settings(
        app_env="test",
        storage_backend="local",
        auth_mode="local",
        notification_mode="local",
        upload_mode="local",
        aws_region="us-east-1",
        aws_endpoint_url=None,
        dynamodb_table_prefix="test",
        cognito_user_pool_id="",
        cognito_app_client_id="",
        sns_topic_arn="",
        s3_bucket_name="",
        cloudwatch_log_group="/test",
        local_db_path=str(tmp_path / "seeded.db"),
        local_upload_dir=str(tmp_path / "uploads"),
        jwt_secret="test-secret-key-for-seeded-pytest",
        cors_allowed_origins=["http://localhost:5173"],
        auto_seed_demo=True,
    )
    ctx = build_context(settings)
    # Idempotency check: second call must return False
    assert seed_demo_data_if_empty(ctx.repo) is False
    reset_app_context(ctx)

    with TestClient(app) as tc:
        # All 4 demo accounts can log in
        tokens = {}
        for email, pwd in [
            ("donor@blanketrun.org", "Warmth2026!"),
            ("shelter@blanketrun.org", "Warmth2026!"),
            ("volunteer@blanketrun.org", "Warmth2026!"),
            ("admin@blanketrun.org", "AdminWarmth2026!"),
        ]:
            resp = tc.post("/api/auth/login", json={"email": email, "password": pwd})
            assert resp.status_code == 200
            tokens[email] = resp.json()["data"]["token"]

        # Public stats populated from seeded DB records without private fields
        stats_resp = tc.get("/api/public/stats")
        assert stats_resp.status_code == 200
        stats = stats_resp.json()["data"]
        assert stats["has_demo_data"] is True
        assert stats["summary"]["total_donations"] >= 5
        assert len(stats["monthly_trends"]) >= 2
        assert "Warmth2026" not in str(stats)

        # Notifications read flow
        notif_resp = tc.get("/api/notifications", headers=_auth_headers(tokens["donor@blanketrun.org"]))
        assert notif_resp.status_code == 200
        assert notif_resp.json()["data"]["unread_count"] >= 1
        assert (
            tc.post(
                "/api/notifications/read-all",
                headers=_auth_headers(tokens["donor@blanketrun.org"]),
            ).status_code
            == 200
        )

        # Admin assigns volunteer to seeded unclaimed match mch_demo_003
        assign_resp = tc.post(
            "/api/admin/matches/mch_demo_003/assign",
            headers=_auth_headers(tokens["admin@blanketrun.org"]),
            json={"volunteer_id": "usr_demo_vol1"},
        )
        assert assign_resp.status_code == 201

        # Shelter profile update syncs shelter_name on existing requests
        prof_resp = tc.put(
            "/api/auth/profile",
            headers=_auth_headers(tokens["shelter@blanketrun.org"]),
            json={"shelter_name": "Haven Hope Sanctuary"},
        )
        assert prof_resp.status_code == 200
        reqs = tc.get("/api/requests/my", headers=_auth_headers(tokens["shelter@blanketrun.org"])).json()["data"]["items"]
        assert all(r["shelter_name"] == "Haven Hope Sanctuary" for r in reqs)

    reset_app_context(None)


