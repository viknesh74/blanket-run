"""Unified AWS Lambda API Gateway router dispatching all REST endpoints."""

from __future__ import annotations

import re
import time
from typing import Any

from backend.functions import (
    admin_handler,
    auth_handler,
    donations_handler,
    matching_handler,
    notifications_handler,
    public_handler,
    requests_handler,
    volunteers_handler,
)
from backend.functions.context import get_app_context, get_header
from backend.utils.cloudwatch_logger import log_event
from backend.utils.errors import AppError
from backend.utils.responses import cors_headers, error_response


def _extract_method_and_path(event: dict[str, Any]) -> tuple[str, str]:
    method = (
        event.get("httpMethod")
        or (event.get("requestContext") or {}).get("http", {}).get("method")
        or "GET"
    ).upper()
    path = (
        event.get("path")
        or event.get("rawPath")
        or "/"
    )
    # Strip API Gateway stage prefix if present (e.g. /prod/api/...)
    if "/api/" in path:
        path = path[path.index("/api/") :]
    return method, path.rstrip("/") or "/"


ROUTES: list[tuple[str, str, Any]] = [
    # Public
    ("GET", r"^/api/public/health$", public_handler.health_handler),
    ("GET", r"^/api/public/stats$", public_handler.public_stats_handler),
    ("POST", r"^/api/public/contact$", public_handler.contact_submit_handler),
    # Auth
    ("POST", r"^/api/auth/register$", auth_handler.register_handler),
    ("POST", r"^/api/auth/login$", auth_handler.login_handler),
    ("GET", r"^/api/auth/me$", auth_handler.get_me_handler),
    ("PUT", r"^/api/auth/profile$", auth_handler.update_profile_handler),
    ("PATCH", r"^/api/auth/profile$", auth_handler.update_profile_handler),
    # Donations
    ("POST", r"^/api/donations$", donations_handler.create_donation_handler),
    ("GET", r"^/api/donations/my$", donations_handler.list_my_donations_handler),
    ("GET", r"^/api/donations/available$", donations_handler.list_available_donations_handler),
    ("GET", r"^/api/donations/(?P<donation_id>[^/]+)$", donations_handler.get_donation_details_handler),
    ("PUT", r"^/api/donations/(?P<donation_id>[^/]+)$", donations_handler.update_donation_handler),
    ("DELETE", r"^/api/donations/(?P<donation_id>[^/]+)$", donations_handler.cancel_donation_handler),
    ("POST", r"^/api/donations/(?P<donation_id>[^/]+)/cancel$", donations_handler.cancel_donation_handler),
    # Shelter Requests & Delivery Confirmations
    ("POST", r"^/api/requests$", requests_handler.create_request_handler),
    ("GET", r"^/api/requests/my$", requests_handler.list_my_requests_handler),
    ("GET", r"^/api/requests/open$", requests_handler.list_open_requests_handler),
    ("GET", r"^/api/requests/(?P<request_id>[^/]+)$", requests_handler.get_request_details_handler),
    ("PUT", r"^/api/requests/(?P<request_id>[^/]+)$", requests_handler.update_request_handler),
    ("DELETE", r"^/api/requests/(?P<request_id>[^/]+)$", requests_handler.cancel_request_handler),
    ("POST", r"^/api/requests/(?P<request_id>[^/]+)/cancel$", requests_handler.cancel_request_handler),
    ("GET", r"^/api/shelter/matches$", requests_handler.list_shelter_matches_handler),
    ("POST", r"^/api/shelter/matches/(?P<match_id>[^/]+)/confirm$", requests_handler.confirm_delivery_handler),
    # Matching
    ("GET", r"^/api/matches$", matching_handler.list_matches_handler),
    ("GET", r"^/api/matches/candidates$", matching_handler.find_candidates_handler),
    ("POST", r"^/api/matches/run$", matching_handler.run_matching_handler),
    ("POST", r"^/api/matches/allocate$", matching_handler.allocate_match_handler),
    ("GET", r"^/api/matches/(?P<match_id>[^/]+)$", matching_handler.get_match_status_handler),
    # Volunteer
    ("GET", r"^/api/volunteer/tasks$", volunteers_handler.list_available_tasks_handler),
    ("POST", r"^/api/volunteer/tasks/(?P<match_id>[^/]+)/accept$", volunteers_handler.accept_task_handler),
    ("GET", r"^/api/volunteer/assignments$", volunteers_handler.list_my_assignments_handler),
    (
        "PATCH",
        r"^/api/volunteer/assignments/(?P<assignment_id>[^/]+)/pickup$",
        volunteers_handler.update_pickup_status_handler,
    ),
    (
        "PATCH",
        r"^/api/volunteer/assignments/(?P<assignment_id>[^/]+)/delivery$",
        volunteers_handler.update_delivery_status_handler,
    ),
    ("GET", r"^/api/volunteer/stats$", volunteers_handler.volunteer_stats_handler),
    # Admin
    ("GET", r"^/api/admin/stats$", admin_handler.admin_stats_handler),
    ("GET", r"^/api/admin/users$", admin_handler.admin_list_users_handler),
    ("PATCH", r"^/api/admin/users/(?P<user_id>[^/]+)$", admin_handler.admin_update_user_handler),
    ("GET", r"^/api/admin/donations$", admin_handler.admin_list_donations_handler),
    ("GET", r"^/api/admin/requests$", admin_handler.admin_list_requests_handler),
    ("GET", r"^/api/admin/deliveries$", admin_handler.admin_list_deliveries_handler),
    ("POST", r"^/api/admin/matches/(?P<match_id>[^/]+)/assign$", admin_handler.admin_assign_volunteer_handler),
    ("GET", r"^/api/admin/reports$", admin_handler.admin_reports_handler),
    # Notifications & Uploads
    ("GET", r"^/api/notifications$", notifications_handler.list_notifications_handler),
    ("POST", r"^/api/notifications/read-all$", notifications_handler.mark_all_read_handler),
    (
        "POST",
        r"^/api/notifications/(?P<notification_id>[^/]+)/read$",
        notifications_handler.mark_notification_read_handler,
    ),
    ("POST", r"^/api/uploads/image$", notifications_handler.upload_image_handler),
    ("POST", r"^/api/uploads/presign$", notifications_handler.presign_upload_handler),
]


def lambda_handler(event: dict[str, Any], _context: Any = None) -> dict[str, Any]:
    start = time.perf_counter()
    origin = get_header(event, "Origin")
    method, path = _extract_method_and_path(event)

    if method == "OPTIONS":
        return {"statusCode": 204, "headers": cors_headers(origin), "body": ""}

    ctx = get_app_context()
    try:
        for route_method, pattern, handler in ROUTES:
            if route_method != method:
                continue
            match = re.match(pattern, path)
            if match:
                resp = handler(event, ctx, origin, **match.groupdict())
                elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
                log_event(
                    ctx.logger,
                    "INFO",
                    "API request handled",
                    method=method,
                    path=path,
                    status_code=resp.get("statusCode"),
                    latency_ms=elapsed_ms,
                )
                return resp

        return error_response(404, f"Endpoint not found: {method} {path}", "NOT_FOUND", origin=origin)
    except AppError as exc:
        return error_response(exc.status_code, exc.message, exc.error_code, origin=origin)
    except Exception as exc:
        log_event(ctx.logger, "ERROR", "Unhandled exception", method=method, path=path, error=str(exc))
        return error_response(500, "Internal server error", "INTERNAL_ERROR", origin=origin)
