"""Lambda / API Gateway HTTP response helpers."""

from __future__ import annotations

import json
import os
from typing import Any


def cors_headers(origin: str | None = None) -> dict[str, str]:
    allowed = [
        o.strip()
        for o in os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
        if o.strip()
    ]
    if origin and (origin in allowed or (os.getenv("VERCEL") == "1" and origin.endswith(".vercel.app"))):
        allow_origin = origin
    else:
        allow_origin = allowed[0] if allowed else "*"
    return {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": allow_origin,
        "Access-Control-Allow-Headers": "Content-Type,Authorization,X-Amz-Date,X-Api-Key",
        "Access-Control-Allow-Methods": "GET,POST,PUT,PATCH,DELETE,OPTIONS",
    }


def json_response(status_code: int, payload: Any, origin: str | None = None) -> dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": cors_headers(origin),
        "body": json.dumps(payload, default=str),
    }


def ok(data: Any, origin: str | None = None) -> dict[str, Any]:
    return json_response(200, {"success": True, "data": data}, origin)


def created(data: Any, origin: str | None = None) -> dict[str, Any]:
    return json_response(201, {"success": True, "data": data}, origin)


def error_response(
    status_code: int,
    message: str,
    error_code: str = "ERROR",
    details: Any = None,
    origin: str | None = None,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "success": False,
        "error": {
            "code": error_code,
            "message": message,
        },
    }
    if details is not None:
        body["error"]["details"] = details
    return json_response(status_code, body, origin)
