"""Local and Vercel FastAPI gateway wrapping the AWS Lambda router."""

from __future__ import annotations

import os
import re
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse

from backend.functions.context import get_app_context
from backend.functions.router import lambda_handler

app = FastAPI(title="Blanket Run API Gateway", version="1.0.0")

SAFE_FILENAME_RE = re.compile(r"^[a-f0-9]{32}\.(jpg|png|webp)$")
UPLOAD_PATH_RE = re.compile(r"^/api/uploads/(donations|proofs)/([a-f0-9]{32}\.(?:jpg|png|webp))$")


def _serve_upload(purpose: str, filename: str) -> FileResponse:
    if purpose not in ("donations", "proofs") or not SAFE_FILENAME_RE.match(filename):
        raise HTTPException(status_code=404, detail="File not found")
    ctx = get_app_context()
    target = Path(ctx.settings.local_upload_dir).resolve() / purpose / filename
    if not target.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(target)


@app.get("/api/uploads/{purpose}/{filename}")
async def serve_local_upload(purpose: str, filename: str) -> FileResponse:
    return _serve_upload(purpose, filename)


@app.api_route(
    "/{full_path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
)
async def proxy_to_lambda(request: Request, full_path: str) -> Response:
    params = dict(request.query_params)
    rewritten_path = params.pop("__vercel_path", None)
    actual_path = rewritten_path or f"/{full_path}"
    if not actual_path.startswith("/"):
        actual_path = f"/{actual_path}"

    upload_match = UPLOAD_PATH_RE.match(actual_path)
    if request.method == "GET" and upload_match:
        return _serve_upload(upload_match.group(1), upload_match.group(2))

    body_bytes = await request.body()
    event = {
        "httpMethod": request.method,
        "path": actual_path,
        "headers": dict(request.headers),
        "queryStringParameters": params,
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
    import uvicorn

    port = int(os.getenv("API_PORT", "8000"))
    uvicorn.run("backend.local_server:app", host="127.0.0.1", port=port, reload=False)
