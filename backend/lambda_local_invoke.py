"""Invoke the AWS Lambda router locally using an API Gateway proxy event payload."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.functions.router import lambda_handler


def invoke_sample(method: str = "GET", path: str = "/api/public/stats", body: dict | None = None) -> dict:
    event = {
        "httpMethod": method,
        "path": path,
        "headers": {"Origin": "http://127.0.0.1:5173", "Content-Type": "application/json"},
        "queryStringParameters": {},
        "body": json.dumps(body) if body else None,
    }
    return lambda_handler(event, None)


if __name__ == "__main__":
    method = sys.argv[1] if len(sys.argv) > 1 else "GET"
    path = sys.argv[2] if len(sys.argv) > 2 else "/api/public/health"
    resp = invoke_sample(method, path)
    print(json.dumps(resp, indent=2))
