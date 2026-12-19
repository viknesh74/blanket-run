"""Integration test verifying real Boto3 DynamoDB, S3, SNS, and Lambda router against local AWS emulator."""

from __future__ import annotations

import base64
import json

import boto3
import pytest
from moto.server import ThreadedMotoServer

from backend.functions.context import build_context, reset_app_context
from backend.functions.router import lambda_handler
from backend.services.auth_service import hash_password
from backend.services.seed_service import seed_demo_data_if_empty
from backend.utils.config import Settings
from backend.utils.security import utc_now_iso
from infrastructure.bootstrap_local_aws import ensure_local_aws_resources


@pytest.fixture()
def aws_local_env(monkeypatch: pytest.MonkeyPatch):
    server = ThreadedMotoServer(ip_address="127.0.0.1", port=0)
    server.start()
    host, port = server.get_host_and_port()
    endpoint = f"http://{host}:{port}"

    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "test")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "test")
    monkeypatch.setenv("AWS_REGION", "ap-south-1")
    monkeypatch.setenv("AWS_ENDPOINT_URL", endpoint)
    monkeypatch.setenv("DYNAMODB_TABLE_PREFIX", "blanket-run-test")
    monkeypatch.setenv("S3_BUCKET_NAME", "blanket-run-test-media")
    monkeypatch.setenv("STORAGE_BACKEND", "aws")
    monkeypatch.setenv("UPLOAD_MODE", "s3")
    monkeypatch.setenv("NOTIFICATION_MODE", "aws")
    monkeypatch.setenv("AUTH_MODE", "local")
    monkeypatch.setenv("AUTO_SEED_DEMO", "true")

    info = ensure_local_aws_resources()

    settings = Settings(
        app_env="test",
        storage_backend="aws",
        auth_mode="local",
        notification_mode="aws",
        upload_mode="s3",
        aws_region="ap-south-1",
        aws_endpoint_url=endpoint,
        dynamodb_table_prefix="blanket-run-test",
        cognito_user_pool_id="",
        cognito_app_client_id="",
        sns_topic_arn=info["sns_topic_arn"],
        s3_bucket_name="blanket-run-test-media",
        cloudwatch_log_group="/aws/lambda/blanket-run-test",
        local_db_path="",
        local_upload_dir="",
        jwt_secret="moto-test-secret-key-for-blanket-run-2026-32bytes",
        cors_allowed_origins=["http://127.0.0.1:5173"],
        auto_seed_demo=False,
    )
    ctx = build_context(settings)
    # Seed admin for verification test
    ctx.repo.create_user(
        {
            "user_id": "usr_ddb_admin",
            "email": "ddb-admin@test.org",
            "name": "DDB Admin",
            "role": "admin",
            "phone": "+1-555-9000",
            "address": "100 Cloud Ave, Denver, CO",
            "city": "Denver",
            "account_status": "active",
            "password_hash": hash_password("AdminPass2026!"),
            "created_at": utc_now_iso(),
        }
    )
    reset_app_context(ctx)
    try:
        yield {"endpoint": endpoint, "bucket": "blanket-run-test-media", "sns_topic": info["sns_topic_arn"]}
    finally:
        reset_app_context(None)
        server.stop()


def _invoke(method: str, path: str, body: dict | None = None, token: str | None = None) -> tuple[int, dict]:
    headers = {"Origin": "http://127.0.0.1:5173", "Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    resp = lambda_handler(
        {
            "httpMethod": method,
            "path": path,
            "headers": headers,
            "queryStringParameters": {},
            "body": json.dumps(body) if body else None,
        },
        None,
    )
    return int(resp["statusCode"]), json.loads(resp["body"])


def test_dynamodb_s3_sns_lambda_end_to_end(aws_local_env):
    # Demo seed idempotency check against DynamoDB
    from backend.functions.context import get_app_context

    assert seed_demo_data_if_empty(get_app_context().repo) is False

    # Register shelter & donor through Lambda router -> DynamoDB
    code, s_res = _invoke(
        "POST",
        "/api/auth/register",
        {
            "name": "Shelter Lead",
            "email": "ddb-shelter@test.org",
            "password": "Password123",
            "role": "shelter",
            "shelter_name": "Cloud Warmth Shelter",
            "phone": "+1-555-4000",
            "address": "400 Cloud St, Denver, CO",
        },
    )
    assert code == 201
    shelter_token = s_res["data"]["token"]

    code, d_res = _invoke(
        "POST",
        "/api/auth/register",
        {
            "name": "Cloud Donor",
            "email": "ddb-donor@test.org",
            "password": "Password123",
            "role": "donor",
            "phone": "+1-555-5000",
            "address": "500 Cloud St, Denver, CO",
        },
    )
    assert code == 201
    donor_token = d_res["data"]["token"]

    # Upload PNG image to S3 via MediaUploadService
    valid_png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    up_code, up_res = _invoke(
        "POST",
        "/api/uploads/image",
        {
            "content_type": "image/png",
            "image_data": base64.b64encode(valid_png).decode("ascii"),
            "purpose": "donations",
        },
        token=donor_token,
    )
    assert up_code == 201
    s3_key = up_res["data"]["object_key"]

    s3 = boto3.client(
        "s3",
        region_name="ap-south-1",
        endpoint_url=aws_local_env["endpoint"],
        aws_access_key_id="test",
        aws_secret_access_key="test",
    )
    head = s3.head_object(Bucket=aws_local_env["bucket"], Key=s3_key)
    assert head["ResponseMetadata"]["HTTPStatusCode"] == 200

    # Create Shelter Request (20 Jackets) & Donation (25 Jackets) -> DynamoDB TransactWriteItems!
    r_code, r_res = _invoke(
        "POST",
        "/api/requests",
        {
            "category": "Jackets",
            "requested_quantity": 20,
            "urgency": "critical",
            "delivery_location": "400 Cloud St, Denver, CO",
            "contact_name": "Shelter Lead",
            "contact_phone": "+1-555-4000",
            "auto_match": False,
        },
        token=shelter_token,
    )
    assert r_code == 201
    req_id = r_res["data"]["request"]["request_id"]

    don_code, don_res = _invoke(
        "POST",
        "/api/donations",
        {
            "category": "Jackets",
            "quantity": 25,
            "condition": "New",
            "pickup_location": "500 Cloud St, Denver, CO",
            "image_url": up_res["data"]["url"],
            "auto_match": True,
        },
        token=donor_token,
    )
    assert don_code == 201
    assert don_res["data"]["donation"]["available_quantity"] == 5
    assert len(don_res["data"]["matches"]) == 1
    match_id = don_res["data"]["matches"][0]["match_id"]
    assert don_res["data"]["matches"][0]["request_id"] == req_id
    assert don_res["data"]["matches"][0]["allocated_quantity"] == 20

    # Volunteer claims pickup atomically via DynamoDB TransactWriteItems and delivers
    v_code, v_res = _invoke(
        "POST",
        "/api/auth/register",
        {
            "name": "Cloud Volunteer",
            "email": "ddb-vol@test.org",
            "password": "Password123",
            "role": "volunteer",
            "phone": "+1-555-6000",
            "address": "600 Cloud St, Denver, CO",
        },
    )
    assert v_code == 201
    vol_token = v_res["data"]["token"]

    acc_code, acc_res = _invoke("POST", f"/api/volunteer/tasks/{match_id}/accept", token=vol_token)
    assert acc_code == 201
    assign_id = acc_res["data"]["assignment"]["assignment_id"]

    assert _invoke("PATCH", f"/api/volunteer/assignments/{assign_id}/pickup", {"status": "collected"}, token=vol_token)[0] == 200
    assert _invoke("PATCH", f"/api/volunteer/assignments/{assign_id}/delivery", {"status": "delivered"}, token=vol_token)[0] == 200
    assert _invoke("POST", f"/api/shelter/matches/{match_id}/confirm", token=shelter_token)[0] == 200

    _, final_don = _invoke("GET", f"/api/donations/{don_res['data']['donation']['donation_id']}", token=donor_token)
    assert final_don["data"]["matches"][0]["shelter_confirmed"] is True
