"""Local FastAPI gateway wrapping the AWS Lambda router for local development and testing."""

from __future__ import annotations

import os
import re
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse

from backend.functions.context import get_app_context
from backend.functions.router import lambda_handler

app = FastAPI(title="Blanket Run Local API Gateway", version="1.0.0")

SAFE_FILENAME_RE = re.compile(r"^[a-f0-9]{32}\.(jpg|png|webp)$")


@app.get("/api/uploads/{purpose}/{filename}")
async def serve_local_upload(purpose: str, filename: str) -> FileResponse:
    if purpose not in ("donations", "proofs") or not SAFE_FILENAME_RE.match(filename):
        raise HTTPException(status_code=404, detail="File not found")
    ctx = get_app_context()
    target = Path(ctx.settings.local_upload_dir).resolve() / purpose / filename
    if not target.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(target)


@app.api_route(
    "/api/{full_path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
)
async def proxy_to_lambda(request: Request, full_path: str) -> Response:
    body_bytes = await request.body()
    event = {
        "httpMethod": request.method,
        "path": f"/api/{full_path}",
        "headers": dict(request.headers),
        "queryStringParameters": dict(request.query_params),
        "body": body_bytes.decode("utf-8") if body_bytes else None,
    }
    lambda_resp = lambda_handler(event, None)
    return Response(
        content=lambda_resp.get("body", ""),
        status_code=int(lambda_resp.get("statusCode", 200)),
        headers=lambda_resp.get("headers") or {},
        media_type="application/json",
    )


if __name__ == "__main__":
    port = int(os.getenv("API_PORT", "8000"))
    uvicorn.run("backend.local_server:app", host="127.0.0.1", port=port, reload=False)
