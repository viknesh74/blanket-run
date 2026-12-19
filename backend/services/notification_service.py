"""In-app notification service integrated with Amazon SNS."""

from __future__ import annotations

import json
import os
import uuid
from typing import Any

import boto3
from botocore.exceptions import ClientError

from backend.services.storage_base import StorageRepository
from backend.utils.cloudwatch_logger import get_logger, log_event
from backend.utils.config import Settings
from backend.utils.security import utc_now_iso

logger = get_logger("blanket_run.notifications")


class NotificationService:
    def __init__(self, repo: StorageRepository, settings: Settings):
        self.repo = repo
        self.settings = settings
        self._sns_client = None

    def _get_sns(self) -> Any:
        if self._sns_client is None:
            kwargs: dict[str, Any] = {"region_name": self.settings.aws_region}
            if self.settings.aws_endpoint_url:
                kwargs["endpoint_url"] = self.settings.aws_endpoint_url
                kwargs["aws_access_key_id"] = os.getenv("AWS_ACCESS_KEY_ID", "test")
                kwargs["aws_secret_access_key"] = os.getenv("AWS_SECRET_ACCESS_KEY", "test")
            self._sns_client = boto3.client("sns", **kwargs)
        return self._sns_client

    def notify(
        self,
        user_id: str,
        title: str,
        message: str,
        event_type: str,
        related_id: str | None = None,
        publish_external: bool = True,
    ) -> dict[str, Any]:
        record = {
            "notification_id": f"ntf_{uuid.uuid4().hex[:12]}",
            "user_id": user_id,
            "title": title,
            "message": message,
            "event_type": event_type,
            "related_id": related_id,
            "read_status": False,
            "created_at": utc_now_iso(),
        }
        created = self.repo.create_notification(record)

        if publish_external:
            self._publish_sns(user_id=user_id, title=title, message=message, event_type=event_type, related_id=related_id)

        return created

    def notify_role(
        self,
        role: str,
        title: str,
        message: str,
        event_type: str,
        related_id: str | None = None,
    ) -> None:
        users = self.repo.list_users(role=role, account_status="active", limit=50)["items"]
        for u in users:
            self.notify(
                user_id=u["user_id"],
                title=title,
                message=message,
                event_type=event_type,
                related_id=related_id,
                publish_external=False,
            )

    def _publish_sns(
        self,
        user_id: str,
        title: str,
        message: str,
        event_type: str,
        related_id: str | None = None,
    ) -> None:
        payload = {
            "user_id": user_id,
            "event_type": event_type,
            "title": title,
            "message": message,
            "related_id": related_id,
        }
        if self.settings.notification_mode == "aws" and self.settings.sns_topic_arn:
            try:
                self._get_sns().publish(
                    TopicArn=self.settings.sns_topic_arn,
                    Subject=f"[Blanket Run] {title}"[:100],
                    Message=json.dumps(payload),
                    MessageAttributes={
                        "event_type": {"DataType": "String", "StringValue": event_type},
                        "user_id": {"DataType": "String", "StringValue": user_id},
                    },
                )
                log_event(logger, "INFO", "Published notification to SNS", **payload)
            except ClientError as exc:
                log_event(logger, "ERROR", "Failed to publish SNS notification", error=str(exc), **payload)
        else:
            log_event(logger, "INFO", "Local notification dispatched (SNS mock)", **payload)
