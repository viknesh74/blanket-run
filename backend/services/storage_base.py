"""Abstract storage repository contract shared by Local SQLite and AWS DynamoDB adapters."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class StorageRepository(ABC):
    # --- Users ---
    @abstractmethod
    def create_user(self, user: dict[str, Any]) -> dict[str, Any]:
        pass

    @abstractmethod
    def get_user_by_id(self, user_id: str) -> dict[str, Any] | None:
        pass

    @abstractmethod
    def get_user_by_email(self, email: str) -> dict[str, Any] | None:
        pass

    @abstractmethod
    def update_user(self, user_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        pass

    @abstractmethod
    def list_users(
        self,
        role: str | None = None,
        account_status: str | None = None,
        verification_status: str | None = None,
        limit: int = 20,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        pass

    # --- Donations ---
    @abstractmethod
    def create_donation(self, donation: dict[str, Any]) -> dict[str, Any]:
        pass

    @abstractmethod
    def get_donation_by_id(self, donation_id: str) -> dict[str, Any] | None:
        pass

    @abstractmethod
    def update_donation(self, donation_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        pass

    @abstractmethod
    def list_donations(
        self,
        donor_id: str | None = None,
        category: str | None = None,
        status: str | None = None,
        only_available: bool = False,
        limit: int = 20,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        pass

    # --- Shelter Requests ---
    @abstractmethod
    def create_request(self, req: dict[str, Any]) -> dict[str, Any]:
        pass

    @abstractmethod
    def get_request_by_id(self, request_id: str) -> dict[str, Any] | None:
        pass

    @abstractmethod
    def update_request(self, request_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        pass

    @abstractmethod
    def list_requests(
        self,
        shelter_id: str | None = None,
        category: str | None = None,
        urgency: str | None = None,
        status: str | None = None,
        only_open: bool = False,
        limit: int = 20,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        pass

    # --- Matches & Atomic Allocation ---
    @abstractmethod
    def allocate_match_atomic(
        self,
        donation_id: str,
        request_id: str,
        allocated_quantity: int,
        match_record: dict[str, Any],
        new_donation_status: str,
        new_request_status: str,
        now_iso: str,
    ) -> dict[str, Any]:
        """Atomically decrement donation available_quantity, decrement request remaining_quantity, and insert match."""
        pass

    @abstractmethod
    def get_match_by_id(self, match_id: str) -> dict[str, Any] | None:
        pass

    @abstractmethod
    def update_match(self, match_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        pass

    @abstractmethod
    def list_matches(
        self,
        donation_id: str | None = None,
        request_id: str | None = None,
        donor_id: str | None = None,
        shelter_id: str | None = None,
        status: str | None = None,
        limit: int = 50,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        pass

    # --- Volunteer Assignments ---
    @abstractmethod
    def claim_match_atomic(
        self,
        match_id: str,
        volunteer_id: str,
        assignment_record: dict[str, Any],
        now_iso: str,
    ) -> dict[str, Any]:
        """Atomically transition a Matched item to Pickup Assigned and create VolunteerAssignment."""
        pass

    @abstractmethod
    def get_assignment_by_id(self, assignment_id: str) -> dict[str, Any] | None:
        pass

    @abstractmethod
    def get_assignment_by_match_id(self, match_id: str) -> dict[str, Any] | None:
        pass

    @abstractmethod
    def update_assignment(self, assignment_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        pass

    @abstractmethod
    def list_assignments(
        self,
        volunteer_id: str | None = None,
        delivery_status: str | None = None,
        limit: int = 50,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        pass

    # --- Notifications ---
    @abstractmethod
    def create_notification(self, notification: dict[str, Any]) -> dict[str, Any]:
        pass

    @abstractmethod
    def list_notifications(
        self,
        user_id: str,
        limit: int = 30,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        pass

    @abstractmethod
    def mark_notification_read(self, notification_id: str, user_id: str) -> dict[str, Any] | None:
        pass

    @abstractmethod
    def mark_all_notifications_read(self, user_id: str) -> int:
        pass

    # --- Audit Logs & Contact ---
    @abstractmethod
    def create_audit_log(self, log: dict[str, Any]) -> dict[str, Any]:
        pass

    @abstractmethod
    def list_audit_logs(self, limit: int = 50, cursor: str | None = None) -> dict[str, Any]:
        pass

    @abstractmethod
    def create_contact_message(self, msg: dict[str, Any]) -> dict[str, Any]:
        pass

    @abstractmethod
    def list_contact_messages(self, limit: int = 50, cursor: str | None = None) -> dict[str, Any]:
        pass
