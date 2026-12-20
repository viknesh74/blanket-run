"""Vercel Python serverless entrypoint exposing the FastAPI Blanket Run app."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = str(Path(__file__).resolve().parents[1])
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from backend.local_server import app  # noqa: E402, F401
