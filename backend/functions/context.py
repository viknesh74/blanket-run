"""Lambda shared dependency container, request parsing, and RBAC guards."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Type, TypeVar

from pydantic import BaseModel
from pydantic import ValidationError as PydanticValidationError

from backend.services.auth_service import AuthService
from backend.services.dynamodb_adapter import DynamoDBRepository
from backend.services.local_db_adapter import LocalSQLiteRepository
from backend.services.matching_service import MatchingService
from backend.services.notification_service import NotificationService
from backend.services.s3_service import MediaUploadService
from backend.services.seed_service import seed_demo_data_if_empty
from backend.services.storage_base import StorageRepository
from backend.utils.cloudwatch_logger import get_logger
from backend.utils.config import Settings, load_settings
from backend.utils.errors import ForbiddenError, ValidationError

T = TypeVar("T", bound=BaseModel)


@dataclass
class AppContext:
    settings: Settings
    repo: StorageRepository
    auth: AuthService
    notifier: NotificationService
    uploader: MediaUploadService
    matcher: MatchingService
    logger: Any


_cached_ctx: AppContext | None = None


def build_context(settings: Settings | None = None) -> AppContext:
    cfg = settings or load_settings()
    if cfg.storage_backend == "aws":
        repo: StorageRepository = DynamoDBRepository(
            cfg.aws_region,
            cfg.dynamodb_table_prefix,
            endpoint_url=cfg.aws_endpoint_url,
        )
        if cfg.auto_seed_demo and cfg.aws_endpoint_url:
            try:
                seed_demo_data_if_empty(repo)
            except Exception:
                pass
    else:
        repo = LocalSQLiteRepository(cfg.local_db_path)
        if cfg.auto_seed_demo:
            seed_demo_data_if_empty(repo)

    auth = AuthService(repo, cfg)
    notifier = NotificationService(repo, cfg)
    uploader = MediaUploadService(cfg)
    matcher = MatchingService(repo, notifier)
    logger = get_logger("blanket_run.api")
    return AppContext(
        settings=cfg,
        repo=repo,
        auth=auth,
        notifier=notifier,
        uploader=uploader,
        matcher=matcher,
        logger=logger,
    )


def get_app_context() -> AppContext:
    global _cached_ctx
    if _cached_ctx is None:
        _cached_ctx = build_context()
    return _cached_ctx


def reset_app_context(new_ctx: AppContext | None = None) -> None:
    global _cached_ctx
    _cached_ctx = new_ctx


def get_header(event: dict[str, Any], name: str) -> str | None:
    headers = event.get("headers") or {}
    lower_target = name.lower()
    for k, v in headers.items():
        if k.lower() == lower_target:
            return v
    return None


def parse_json_body(event: dict[str, Any]) -> dict[str, Any]:
    raw = event.get("body")
    if raw is None or raw == "":
        return {}
    if isinstance(raw, dict):
        return raw
    try:
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValidationError("JSON body must be an object")
        return data
    except json.JSONDecodeError as exc:
        raise ValidationError("Invalid JSON request body") from exc


def parse_model(event: dict[str, Any], model_cls: Type[T]) -> T:
    raw = parse_json_body(event)
    try:
        return model_cls(**raw)
    except PydanticValidationError as exc:
        first = exc.errors()[0] if exc.errors() else {"msg": "Invalid input"}
        field = ".".join(str(p) for p in first.get("loc", []))
        msg = f"{field}: {first.get('msg')}" if field else str(first.get("msg"))
        raise ValidationError(msg) from exc


def require_auth(
    event: dict[str, Any],
    ctx: AppContext,
    allowed_roles: tuple[str, ...] | list[str] | None = None,
) -> dict[str, Any]:
    auth_header = get_header(event, "Authorization")
    user = ctx.auth.authenticate_token(auth_header)
    if allowed_roles and user.get("role") not in allowed_roles:
        raise ForbiddenError("You do not have permission to perform this action")
    return user


def query_param(event: dict[str, Any], name: str, default: str | None = None) -> str | None:
    params = event.get("queryStringParameters") or {}
    val = params.get(name)
    if val is None or val == "":
        return default
    return str(val)


def get_pagination(event: dict[str, Any]) -> tuple[int, str | None]:
    raw_limit = query_param(event, "limit", "20")
    try:
        limit = max(1, min(100, int(raw_limit or "20")))
    except ValueError:
        limit = 20
    cursor = query_param(event, "cursor")
    return limit, cursor
