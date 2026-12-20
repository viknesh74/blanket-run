"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    app_env: str
    storage_backend: str
    auth_mode: str
    notification_mode: str
    upload_mode: str
    aws_region: str
    aws_endpoint_url: str | None
    dynamodb_table_prefix: str
    cognito_user_pool_id: str
    cognito_app_client_id: str
    sns_topic_arn: str
    s3_bucket_name: str
    cloudwatch_log_group: str
    local_db_path: str
    local_upload_dir: str
    jwt_secret: str
    cors_allowed_origins: list[str]
    auto_seed_demo: bool


def _load_dotenv_if_present() -> None:
    """Populate unset environment variables from workspace .env during local runs."""
    env_file = BASE_DIR / ".env"
    if not env_file.is_file():
        return
    for raw_line in env_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, val)


def load_settings() -> Settings:
    _load_dotenv_if_present()
    origins_raw = os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    )
    origins = [o.strip() for o in origins_raw.split(",") if o.strip()]

    if os.getenv("VERCEL") == "1":
        default_db = "/tmp/blanket_run.db"
        default_uploads = "/tmp/blanket_run_uploads"
    else:
        default_db = str(BASE_DIR / "backend" / "local_data" / "blanket_run.db")
        default_uploads = str(BASE_DIR / "backend" / "local_data" / "uploads")

    return Settings(
        app_env=os.getenv("APP_ENV", "local"),
        storage_backend=os.getenv("STORAGE_BACKEND", "local").lower(),
        auth_mode=os.getenv("AUTH_MODE", "local").lower(),
        notification_mode=os.getenv("NOTIFICATION_MODE", "local").lower(),
        upload_mode=os.getenv("UPLOAD_MODE", "local").lower(),
        aws_region=os.getenv("AWS_REGION", "ap-south-1"),
        aws_endpoint_url=os.getenv("AWS_ENDPOINT_URL") or None,
        dynamodb_table_prefix=os.getenv("DYNAMODB_TABLE_PREFIX", "blanket-run-dev"),
        cognito_user_pool_id=os.getenv("COGNITO_USER_POOL_ID", ""),
        cognito_app_client_id=os.getenv("COGNITO_APP_CLIENT_ID", ""),
        sns_topic_arn=os.getenv("SNS_TOPIC_ARN", ""),
        s3_bucket_name=os.getenv("S3_BUCKET_NAME", ""),
        cloudwatch_log_group=os.getenv("CLOUDWATCH_LOG_GROUP", "/aws/lambda/blanket-run-api"),
        local_db_path=os.getenv("LOCAL_DB_PATH", default_db),
        local_upload_dir=os.getenv("LOCAL_UPLOAD_DIR", default_uploads),
        jwt_secret=os.getenv("JWT_SECRET", "blanket-run-dev-secret-key-change-in-prod-2026"),
        cors_allowed_origins=origins,
        auto_seed_demo=os.getenv("AUTO_SEED_DEMO", "true").lower() == "true",
    )
