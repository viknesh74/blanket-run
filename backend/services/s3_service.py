"""Secure image upload service supporting Local filesystem and Amazon S3."""

from __future__ import annotations

import base64
import os
import uuid
from pathlib import Path
from typing import Any

import boto3
from botocore.exceptions import ClientError

from backend.utils.config import Settings
from backend.utils.errors import ValidationError

ALLOWED_MIME_TYPES = {
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}
ALLOWED_PURPOSES = {"donations", "proofs"}
MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB


def _validate_image_magic(raw: bytes, ext: str) -> None:
    if len(raw) == 0:
        raise ValidationError("Uploaded file is empty")
    if len(raw) > MAX_IMAGE_BYTES:
        raise ValidationError("Image must be 5 MB or smaller")
    if ext == ".jpg":
        if not raw.startswith(b"\xff\xd8\xff"):
            raise ValidationError("File content does not match JPEG image signature")
    elif ext == ".png":
        if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValidationError("File content does not match PNG image signature")
    elif ext == ".webp":
        if not (raw.startswith(b"RIFF") and raw[8:12] == b"WEBP"):
            raise ValidationError("File content does not match WebP image signature")


class MediaUploadService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.local_dir = Path(settings.local_upload_dir)
        self.local_dir.mkdir(parents=True, exist_ok=True)
        self._s3_client = None

    def _get_s3(self) -> Any:
        if self._s3_client is None:
            kwargs: dict[str, Any] = {"region_name": self.settings.aws_region}
            if self.settings.aws_endpoint_url:
                kwargs["endpoint_url"] = self.settings.aws_endpoint_url
                kwargs["aws_access_key_id"] = os.getenv("AWS_ACCESS_KEY_ID", "test")
                kwargs["aws_secret_access_key"] = os.getenv("AWS_SECRET_ACCESS_KEY", "test")
            self._s3_client = boto3.client("s3", **kwargs)
        return self._s3_client

    def upload_base64_image(
        self,
        data_url_or_b64: str,
        content_type: str | None,
        purpose: str = "donations",
    ) -> dict[str, str]:
        if purpose not in ALLOWED_PURPOSES:
            raise ValidationError("Invalid upload purpose")

        raw_b64 = data_url_or_b64.strip()
        detected_mime = (content_type or "").lower().strip()
        if raw_b64.startswith("data:"):
            try:
                header, raw_b64 = raw_b64.split(",", 1)
                if ";" in header:
                    detected_mime = header[5:].split(";", 1)[0].lower()
            except ValueError as exc:
                raise ValidationError("Malformed image data URL") from exc

        if detected_mime not in ALLOWED_MIME_TYPES:
            raise ValidationError("Only JPEG, PNG, and WebP images are permitted")
        ext = ALLOWED_MIME_TYPES[detected_mime]

        try:
            raw_bytes = base64.b64decode(raw_b64, validate=True)
        except Exception as exc:
            raise ValidationError("Invalid base64 image payload") from exc

        _validate_image_magic(raw_bytes, ext)
        filename = f"{uuid.uuid4().hex}{ext}"
        object_key = f"{purpose}/{filename}"

        if self.settings.upload_mode == "s3" and self.settings.s3_bucket_name:
            s3 = self._get_s3()
            try:
                s3.put_object(
                    Bucket=self.settings.s3_bucket_name,
                    Key=object_key,
                    Body=raw_bytes,
                    ContentType=detected_mime,
                    ServerSideEncryption="AES256",
                )
                signed_url = s3.generate_presigned_url(
                    "get_object",
                    Params={"Bucket": self.settings.s3_bucket_name, "Key": object_key},
                    ExpiresIn=3600 * 24 * 7,
                )
                return {"object_key": object_key, "url": signed_url}
            except ClientError as exc:
                raise ValidationError("Failed to upload image to S3") from exc

        target_dir = self.local_dir / purpose
        target_dir.mkdir(parents=True, exist_ok=True)
        target_file = target_dir / filename
        target_file.write_bytes(raw_bytes)
        return {"object_key": object_key, "url": f"/api/uploads/{purpose}/{filename}"}

    def create_s3_presigned_put(self, content_type: str, purpose: str = "donations") -> dict[str, str]:
        if purpose not in ALLOWED_PURPOSES:
            raise ValidationError("Invalid upload purpose")
        mime = content_type.lower().strip()
        if mime not in ALLOWED_MIME_TYPES:
            raise ValidationError("Only JPEG, PNG, and WebP images are permitted")
        ext = ALLOWED_MIME_TYPES[mime]
        object_key = f"{purpose}/{uuid.uuid4().hex}{ext}"
        if self.settings.upload_mode == "s3" and self.settings.s3_bucket_name:
            s3 = self._get_s3()
            upload_url = s3.generate_presigned_url(
                "put_object",
                Params={
                    "Bucket": self.settings.s3_bucket_name,
                    "Key": object_key,
                    "ContentType": mime,
                    "ServerSideEncryption": "AES256",
                },
                ExpiresIn=300,
            )
            read_url = s3.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.settings.s3_bucket_name, "Key": object_key},
                ExpiresIn=3600 * 24,
            )
            return {"object_key": object_key, "upload_url": upload_url, "url": read_url}
        return {
            "object_key": object_key,
            "upload_url": "",
            "url": f"/api/uploads/{object_key}",
            "mode": "local",
        }
