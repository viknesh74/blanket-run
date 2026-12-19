"""Local SQLite development data adapter replicating DynamoDB tables and atomic transactions."""

from __future__ import annotations

import json
import sqlite3
import threading
from pathlib import Path
from typing import Any

from backend.services.storage_base import StorageRepository
from backend.utils.errors import ConflictError, NotFoundError


class LocalSQLiteRepository(StorageRepository):
    """Thread-safe SQLite adapter with conditional atomic updates matching DynamoDB semantics."""

    def __init__(self, db_path: str):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, check_same_thread=False, timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        return conn

    def _init_schema(self) -> None:
        with self._lock:
            conn = self._connect()
            try:
                conn.executescript(
                    """
                    CREATE TABLE IF NOT EXISTS users (
                        user_id TEXT PRIMARY KEY,
                        email TEXT UNIQUE NOT NULL,
                        name TEXT NOT NULL,
                        role TEXT NOT NULL,
                        phone TEXT NOT NULL,
                        address TEXT NOT NULL,
                        city TEXT,
                        shelter_name TEXT,
                        registration_number TEXT,
                        verification_status TEXT,
                        vehicle_type TEXT,
                        availability TEXT,
                        account_status TEXT NOT NULL DEFAULT 'active',
                        password_hash TEXT,
                        is_demo INTEGER NOT NULL DEFAULT 0,
                        created_at TEXT NOT NULL,
                        updated_at TEXT
                    );
                    CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
                    CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

                    CREATE TABLE IF NOT EXISTS donations (
                        donation_id TEXT PRIMARY KEY,
                        donor_id TEXT NOT NULL,
                        category TEXT NOT NULL,
                        quantity INTEGER NOT NULL,
                        available_quantity INTEGER NOT NULL,
                        condition TEXT NOT NULL,
                        pickup_location TEXT NOT NULL,
                        pickup_city TEXT,
                        notes TEXT,
                        image_url TEXT,
                        status TEXT NOT NULL,
                        is_completed INTEGER NOT NULL DEFAULT 0,
                        is_demo INTEGER NOT NULL DEFAULT 0,
                        created_at TEXT NOT NULL,
                        updated_at TEXT
                    );
                    CREATE INDEX IF NOT EXISTS idx_donations_donor ON donations(donor_id);
                    CREATE INDEX IF NOT EXISTS idx_donations_cat_avail ON donations(category, available_quantity);

                    CREATE TABLE IF NOT EXISTS shelter_requests (
                        request_id TEXT PRIMARY KEY,
                        shelter_id TEXT NOT NULL,
                        shelter_name TEXT,
                        shelter_verification_status TEXT,
                        category TEXT NOT NULL,
                        requested_quantity INTEGER NOT NULL,
                        remaining_quantity INTEGER NOT NULL,
                        urgency TEXT NOT NULL,
                        delivery_location TEXT NOT NULL,
                        delivery_city TEXT,
                        contact_name TEXT NOT NULL,
                        contact_phone TEXT NOT NULL,
                        notes TEXT,
                        status TEXT NOT NULL,
                        is_demo INTEGER NOT NULL DEFAULT 0,
                        created_at TEXT NOT NULL,
                        updated_at TEXT
                    );
                    CREATE INDEX IF NOT EXISTS idx_requests_shelter ON shelter_requests(shelter_id);
                    CREATE INDEX IF NOT EXISTS idx_requests_cat_rem ON shelter_requests(category, remaining_quantity);

                    CREATE TABLE IF NOT EXISTS matches (
                        match_id TEXT PRIMARY KEY,
                        donation_id TEXT NOT NULL,
                        request_id TEXT NOT NULL,
                        donor_id TEXT NOT NULL,
                        shelter_id TEXT NOT NULL,
                        volunteer_id TEXT,
                        category TEXT NOT NULL,
                        allocated_quantity INTEGER NOT NULL,
                        status TEXT NOT NULL,
                        shelter_confirmed INTEGER NOT NULL DEFAULT 0,
                        confirmed_at TEXT,
                        match_score REAL DEFAULT 0,
                        is_demo INTEGER NOT NULL DEFAULT 0,
                        created_at TEXT NOT NULL,
                        updated_at TEXT
                    );
                    CREATE INDEX IF NOT EXISTS idx_matches_donation ON matches(donation_id);
                    CREATE INDEX IF NOT EXISTS idx_matches_request ON matches(request_id);
                    CREATE INDEX IF NOT EXISTS idx_matches_status ON matches(status);

                    CREATE TABLE IF NOT EXISTS volunteer_assignments (
                        assignment_id TEXT PRIMARY KEY,
                        volunteer_id TEXT NOT NULL,
                        match_id TEXT UNIQUE NOT NULL,
                        pickup_status TEXT NOT NULL,
                        delivery_status TEXT NOT NULL,
                        proof_image_url TEXT,
                        delivery_notes TEXT,
                        is_demo INTEGER NOT NULL DEFAULT 0,
                        assigned_at TEXT NOT NULL,
                        collected_at TEXT,
                        delivered_at TEXT,
                        completed_at TEXT
                    );
                    CREATE INDEX IF NOT EXISTS idx_assign_volunteer ON volunteer_assignments(volunteer_id);

                    CREATE TABLE IF NOT EXISTS notifications (
                        notification_id TEXT PRIMARY KEY,
                        user_id TEXT NOT NULL,
                        title TEXT NOT NULL,
                        message TEXT NOT NULL,
                        event_type TEXT,
                        related_id TEXT,
                        read_status INTEGER NOT NULL DEFAULT 0,
                        created_at TEXT NOT NULL
                    );
                    CREATE INDEX IF NOT EXISTS idx_notif_user ON notifications(user_id, created_at);

                    CREATE TABLE IF NOT EXISTS audit_logs (
                        log_id TEXT PRIMARY KEY,
                        actor_id TEXT NOT NULL,
                        actor_role TEXT NOT NULL,
                        action TEXT NOT NULL,
                        target_type TEXT NOT NULL,
                        target_id TEXT NOT NULL,
                        details TEXT,
                        created_at TEXT NOT NULL
                    );

                    CREATE TABLE IF NOT EXISTS contact_messages (
                        message_id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        email TEXT NOT NULL,
                        subject TEXT NOT NULL,
                        message TEXT NOT NULL,
                        status TEXT NOT NULL DEFAULT 'new',
                        created_at TEXT NOT NULL
                    );
                    """
                )
                conn.commit()
            finally:
                conn.close()

    @staticmethod
    def _row_to_dict(row: sqlite3.Row | None, bool_fields: tuple[str, ...] = ()) -> dict[str, Any] | None:
        if row is None:
            return None
        d = dict(row)
        for bf in bool_fields:
            if bf in d and d[bf] is not None:
                d[bf] = bool(d[bf])
        return d

    @staticmethod
    def _paginate(items: list[dict[str, Any]], limit: int, cursor: str | None) -> dict[str, Any]:
        offset = 0
        if cursor:
            try:
                offset = max(0, int(cursor))
            except ValueError:
                offset = 0
        total = len(items)
        page = items[offset : offset + limit]
        next_cursor = str(offset + limit) if (offset + limit) < total else None
        return {"items": page, "next_cursor": next_cursor, "total": total}

    # --- Users ---
    def create_user(self, user: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO users (
                        user_id, email, name, role, phone, address, city, shelter_name,
                        registration_number, verification_status, vehicle_type, availability,
                        account_status, password_hash, is_demo, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        user["user_id"],
                        user["email"].lower(),
                        user["name"],
                        user["role"],
                        user["phone"],
                        user["address"],
                        user.get("city"),
                        user.get("shelter_name"),
                        user.get("registration_number"),
                        user.get("verification_status"),
                        user.get("vehicle_type"),
                        user.get("availability"),
                        user.get("account_status", "active"),
                        user.get("password_hash"),
                        1 if user.get("is_demo") else 0,
                        user["created_at"],
                        user.get("updated_at") or user["created_at"],
                    ),
                )
                conn.commit()
                return self.get_user_by_id(user["user_id"])  # type: ignore[return-value]
            except sqlite3.IntegrityError as exc:
                raise ConflictError("An account with this email already exists") from exc
            finally:
                conn.close()

    def get_user_by_id(self, user_id: str) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
            return self._row_to_dict(row, ("is_demo",))
        finally:
            conn.close()

    def get_user_by_email(self, email: str) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),)).fetchone()
            return self._row_to_dict(row, ("is_demo",))
        finally:
            conn.close()

    def update_user(self, user_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        allowed = {
            "name",
            "phone",
            "address",
            "city",
            "shelter_name",
            "registration_number",
            "verification_status",
            "vehicle_type",
            "availability",
            "account_status",
            "updated_at",
        }
        filtered = {k: v for k, v in updates.items() if k in allowed}
        if not filtered:
            existing = self.get_user_by_id(user_id)
            if not existing:
                raise NotFoundError("User not found")
            return existing
        with self._lock:
            conn = self._connect()
            try:
                cols = ", ".join(f"{k} = ?" for k in filtered)
                vals = list(filtered.values()) + [user_id]
                cur = conn.execute(f"UPDATE users SET {cols} WHERE user_id = ?", vals)
                if cur.rowcount == 0:
                    raise NotFoundError("User not found")
                conn.commit()
                return self.get_user_by_id(user_id)  # type: ignore[return-value]
            finally:
                conn.close()

    def list_users(
        self,
        role: str | None = None,
        account_status: str | None = None,
        verification_status: str | None = None,
        limit: int = 20,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        clauses: list[str] = []
        params: list[Any] = []
        if role:
            clauses.append("role = ?")
            params.append(role)
        if account_status:
            clauses.append("account_status = ?")
            params.append(account_status)
        if verification_status:
            clauses.append("verification_status = ?")
            params.append(verification_status)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        conn = self._connect()
        try:
            rows = conn.execute(
                f"SELECT * FROM users {where} ORDER BY created_at DESC", params
            ).fetchall()
            items = [self._row_to_dict(r, ("is_demo",)) for r in rows]
            return self._paginate([i for i in items if i is not None], limit, cursor)
        finally:
            conn.close()

    # --- Donations ---
    def create_donation(self, donation: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO donations (
                        donation_id, donor_id, category, quantity, available_quantity, condition,
                        pickup_location, pickup_city, notes, image_url, status, is_completed,
                        is_demo, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        donation["donation_id"],
                        donation["donor_id"],
                        donation["category"],
                        donation["quantity"],
                        donation["available_quantity"],
                        donation["condition"],
                        donation["pickup_location"],
                        donation.get("pickup_city"),
                        donation.get("notes", ""),
                        donation.get("image_url"),
                        donation["status"],
                        1 if donation.get("is_completed") else 0,
                        1 if donation.get("is_demo") else 0,
                        donation["created_at"],
                        donation.get("updated_at") or donation["created_at"],
                    ),
                )
                conn.commit()
                return self.get_donation_by_id(donation["donation_id"])  # type: ignore[return-value]
            finally:
                conn.close()

    def get_donation_by_id(self, donation_id: str) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM donations WHERE donation_id = ?", (donation_id,)).fetchone()
            return self._row_to_dict(row, ("is_completed", "is_demo"))
        finally:
            conn.close()

    def update_donation(self, donation_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        allowed = {
            "quantity",
            "available_quantity",
            "condition",
            "pickup_location",
            "pickup_city",
            "notes",
            "image_url",
            "status",
            "is_completed",
            "updated_at",
        }
        filtered: dict[str, Any] = {}
        for k, v in updates.items():
            if k in allowed:
                filtered[k] = (1 if v else 0) if k == "is_completed" else v
        if not filtered:
            existing = self.get_donation_by_id(donation_id)
            if not existing:
                raise NotFoundError("Donation not found")
            return existing
        with self._lock:
            conn = self._connect()
            try:
                cols = ", ".join(f"{k} = ?" for k in filtered)
                vals = list(filtered.values()) + [donation_id]
                cur = conn.execute(f"UPDATE donations SET {cols} WHERE donation_id = ?", vals)
                if cur.rowcount == 0:
                    raise NotFoundError("Donation not found")
                conn.commit()
                return self.get_donation_by_id(donation_id)  # type: ignore[return-value]
            finally:
                conn.close()

    def list_donations(
        self,
        donor_id: str | None = None,
        category: str | None = None,
        status: str | None = None,
        only_available: bool = False,
        limit: int = 20,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        clauses: list[str] = []
        params: list[Any] = []
        if donor_id:
            clauses.append("donor_id = ?")
            params.append(donor_id)
        if category:
            clauses.append("category = ?")
            params.append(category)
        if status:
            clauses.append("status = ?")
            params.append(status)
        if only_available:
            clauses.append("available_quantity > 0 AND status NOT IN ('Cancelled', 'Delivered')")
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        conn = self._connect()
        try:
            rows = conn.execute(
                f"SELECT * FROM donations {where} ORDER BY created_at DESC", params
            ).fetchall()
            items = [self._row_to_dict(r, ("is_completed", "is_demo")) for r in rows]
            return self._paginate([i for i in items if i is not None], limit, cursor)
        finally:
            conn.close()

    # --- Shelter Requests ---
    def create_request(self, req: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO shelter_requests (
                        request_id, shelter_id, shelter_name, shelter_verification_status,
                        category, requested_quantity, remaining_quantity, urgency,
                        delivery_location, delivery_city, contact_name, contact_phone,
                        notes, status, is_demo, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        req["request_id"],
                        req["shelter_id"],
                        req.get("shelter_name"),
                        req.get("shelter_verification_status", "pending"),
                        req["category"],
                        req["requested_quantity"],
                        req["remaining_quantity"],
                        req["urgency"],
                        req["delivery_location"],
                        req.get("delivery_city"),
                        req["contact_name"],
                        req["contact_phone"],
                        req.get("notes", ""),
                        req["status"],
                        1 if req.get("is_demo") else 0,
                        req["created_at"],
                        req.get("updated_at") or req["created_at"],
                    ),
                )
                conn.commit()
                return self.get_request_by_id(req["request_id"])  # type: ignore[return-value]
            finally:
                conn.close()

    def get_request_by_id(self, request_id: str) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM shelter_requests WHERE request_id = ?", (request_id,)).fetchone()
            return self._row_to_dict(row, ("is_demo",))
        finally:
            conn.close()

    def update_request(self, request_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        allowed = {
            "shelter_name",
            "shelter_verification_status",
            "requested_quantity",
            "remaining_quantity",
            "urgency",
            "delivery_location",
            "delivery_city",
            "contact_name",
            "contact_phone",
            "notes",
            "status",
            "updated_at",
        }
        filtered = {k: v for k, v in updates.items() if k in allowed}
        if not filtered:
            existing = self.get_request_by_id(request_id)
            if not existing:
                raise NotFoundError("Shelter request not found")
            return existing
        with self._lock:
            conn = self._connect()
            try:
                cols = ", ".join(f"{k} = ?" for k in filtered)
                vals = list(filtered.values()) + [request_id]
                cur = conn.execute(f"UPDATE shelter_requests SET {cols} WHERE request_id = ?", vals)
                if cur.rowcount == 0:
                    raise NotFoundError("Shelter request not found")
                conn.commit()
                return self.get_request_by_id(request_id)  # type: ignore[return-value]
            finally:
                conn.close()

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
        clauses: list[str] = []
        params: list[Any] = []
        if shelter_id:
            clauses.append("shelter_id = ?")
            params.append(shelter_id)
        if category:
            clauses.append("category = ?")
            params.append(category)
        if urgency:
            clauses.append("urgency = ?")
            params.append(urgency)
        if status:
            clauses.append("status = ?")
            params.append(status)
        if only_open:
            clauses.append("remaining_quantity > 0 AND status NOT IN ('Cancelled', 'Delivered', 'Fulfilled')")
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        conn = self._connect()
        try:
            rows = conn.execute(
                f"SELECT * FROM shelter_requests {where} ORDER BY created_at DESC", params
            ).fetchall()
            items = [self._row_to_dict(r, ("is_demo",)) for r in rows]
            return self._paginate([i for i in items if i is not None], limit, cursor)
        finally:
            conn.close()

    # --- Atomic Match Allocation ---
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
        with self._lock:
            conn = self._connect()
            try:
                conn.execute("BEGIN IMMEDIATE;")
                cur_d = conn.execute(
                    """
                    UPDATE donations
                    SET available_quantity = available_quantity - ?,
                        status = ?,
                        updated_at = ?
                    WHERE donation_id = ?
                      AND available_quantity >= ?
                      AND status NOT IN ('Cancelled', 'Delivered')
                    """,
                    (allocated_quantity, new_donation_status, now_iso, donation_id, allocated_quantity),
                )
                if cur_d.rowcount != 1:
                    conn.rollback()
                    raise ConflictError("Donation no longer has sufficient available quantity")

                cur_r = conn.execute(
                    """
                    UPDATE shelter_requests
                    SET remaining_quantity = remaining_quantity - ?,
                        status = ?,
                        updated_at = ?
                    WHERE request_id = ?
                      AND remaining_quantity >= ?
                      AND status NOT IN ('Cancelled', 'Delivered', 'Fulfilled')
                    """,
                    (allocated_quantity, new_request_status, now_iso, request_id, allocated_quantity),
                )
                if cur_r.rowcount != 1:
                    conn.rollback()
                    raise ConflictError("Shelter request no longer needs that remaining quantity")

                conn.execute(
                    """
                    INSERT INTO matches (
                        match_id, donation_id, request_id, donor_id, shelter_id, volunteer_id,
                        category, allocated_quantity, status, shelter_confirmed, confirmed_at,
                        match_score, is_demo, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        match_record["match_id"],
                        donation_id,
                        request_id,
                        match_record["donor_id"],
                        match_record["shelter_id"],
                        None,
                        match_record["category"],
                        allocated_quantity,
                        match_record["status"],
                        0,
                        None,
                        match_record.get("match_score", 0.0),
                        1 if match_record.get("is_demo") else 0,
                        match_record["created_at"],
                        now_iso,
                    ),
                )
                conn.commit()
                return self.get_match_by_id(match_record["match_id"])  # type: ignore[return-value]
            except Exception:
                try:
                    conn.rollback()
                except Exception:
                    pass
                raise
            finally:
                conn.close()

    def get_match_by_id(self, match_id: str) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM matches WHERE match_id = ?", (match_id,)).fetchone()
            return self._row_to_dict(row, ("shelter_confirmed", "is_demo"))
        finally:
            conn.close()

    def update_match(self, match_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        allowed = {
            "volunteer_id",
            "status",
            "shelter_confirmed",
            "confirmed_at",
            "updated_at",
        }
        filtered: dict[str, Any] = {}
        for k, v in updates.items():
            if k in allowed:
                filtered[k] = (1 if v else 0) if k == "shelter_confirmed" else v
        if not filtered:
            existing = self.get_match_by_id(match_id)
            if not existing:
                raise NotFoundError("Match not found")
            return existing
        with self._lock:
            conn = self._connect()
            try:
                cols = ", ".join(f"{k} = ?" for k in filtered)
                vals = list(filtered.values()) + [match_id]
                cur = conn.execute(f"UPDATE matches SET {cols} WHERE match_id = ?", vals)
                if cur.rowcount == 0:
                    raise NotFoundError("Match not found")
                conn.commit()
                return self.get_match_by_id(match_id)  # type: ignore[return-value]
            finally:
                conn.close()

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
        clauses: list[str] = []
        params: list[Any] = []
        if donation_id:
            clauses.append("donation_id = ?")
            params.append(donation_id)
        if request_id:
            clauses.append("request_id = ?")
            params.append(request_id)
        if donor_id:
            clauses.append("donor_id = ?")
            params.append(donor_id)
        if shelter_id:
            clauses.append("shelter_id = ?")
            params.append(shelter_id)
        if status:
            clauses.append("status = ?")
            params.append(status)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        conn = self._connect()
        try:
            rows = conn.execute(
                f"SELECT * FROM matches {where} ORDER BY created_at DESC", params
            ).fetchall()
            items = [self._row_to_dict(r, ("shelter_confirmed", "is_demo")) for r in rows]
            return self._paginate([i for i in items if i is not None], limit, cursor)
        finally:
            conn.close()

    # --- Volunteer Assignments ---
    def claim_match_atomic(
        self,
        match_id: str,
        volunteer_id: str,
        assignment_record: dict[str, Any],
        now_iso: str,
    ) -> dict[str, Any]:
        with self._lock:
            conn = self._connect()
            try:
                conn.execute("BEGIN IMMEDIATE;")
                cur = conn.execute(
                    """
                    UPDATE matches
                    SET status = 'Pickup Assigned',
                        volunteer_id = ?,
                        updated_at = ?
                    WHERE match_id = ?
                      AND status = 'Matched'
                      AND (volunteer_id IS NULL OR volunteer_id = '')
                    """,
                    (volunteer_id, now_iso, match_id),
                )
                if cur.rowcount != 1:
                    conn.rollback()
                    raise ConflictError("This pickup task has already been accepted or is unavailable")

                conn.execute(
                    """
                    INSERT INTO volunteer_assignments (
                        assignment_id, volunteer_id, match_id, pickup_status, delivery_status,
                        proof_image_url, delivery_notes, is_demo, assigned_at,
                        collected_at, delivered_at, completed_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        assignment_record["assignment_id"],
                        volunteer_id,
                        match_id,
                        assignment_record["pickup_status"],
                        assignment_record["delivery_status"],
                        assignment_record.get("proof_image_url"),
                        assignment_record.get("delivery_notes", ""),
                        1 if assignment_record.get("is_demo") else 0,
                        assignment_record["assigned_at"],
                        assignment_record.get("collected_at"),
                        assignment_record.get("delivered_at"),
                        assignment_record.get("completed_at"),
                    ),
                )
                conn.commit()
                return self.get_assignment_by_id(assignment_record["assignment_id"])  # type: ignore[return-value]
            except sqlite3.IntegrityError as exc:
                conn.rollback()
                raise ConflictError("Assignment already exists for this match") from exc
            except Exception:
                try:
                    conn.rollback()
                except Exception:
                    pass
                raise
            finally:
                conn.close()

    def get_assignment_by_id(self, assignment_id: str) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM volunteer_assignments WHERE assignment_id = ?", (assignment_id,)
            ).fetchone()
            return self._row_to_dict(row, ("is_demo",))
        finally:
            conn.close()

    def get_assignment_by_match_id(self, match_id: str) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM volunteer_assignments WHERE match_id = ?", (match_id,)
            ).fetchone()
            return self._row_to_dict(row, ("is_demo",))
        finally:
            conn.close()

    def update_assignment(self, assignment_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        allowed = {
            "pickup_status",
            "delivery_status",
            "proof_image_url",
            "delivery_notes",
            "collected_at",
            "delivered_at",
            "completed_at",
        }
        filtered = {k: v for k, v in updates.items() if k in allowed}
        if not filtered:
            existing = self.get_assignment_by_id(assignment_id)
            if not existing:
                raise NotFoundError("Assignment not found")
            return existing
        with self._lock:
            conn = self._connect()
            try:
                cols = ", ".join(f"{k} = ?" for k in filtered)
                vals = list(filtered.values()) + [assignment_id]
                cur = conn.execute(
                    f"UPDATE volunteer_assignments SET {cols} WHERE assignment_id = ?", vals
                )
                if cur.rowcount == 0:
                    raise NotFoundError("Assignment not found")
                conn.commit()
                return self.get_assignment_by_id(assignment_id)  # type: ignore[return-value]
            finally:
                conn.close()

    def list_assignments(
        self,
        volunteer_id: str | None = None,
        delivery_status: str | None = None,
        limit: int = 50,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        clauses: list[str] = []
        params: list[Any] = []
        if volunteer_id:
            clauses.append("volunteer_id = ?")
            params.append(volunteer_id)
        if delivery_status:
            clauses.append("delivery_status = ?")
            params.append(delivery_status)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        conn = self._connect()
        try:
            rows = conn.execute(
                f"SELECT * FROM volunteer_assignments {where} ORDER BY assigned_at DESC", params
            ).fetchall()
            items = [self._row_to_dict(r, ("is_demo",)) for r in rows]
            return self._paginate([i for i in items if i is not None], limit, cursor)
        finally:
            conn.close()

    # --- Notifications ---
    def create_notification(self, notification: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO notifications (
                        notification_id, user_id, title, message, event_type,
                        related_id, read_status, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        notification["notification_id"],
                        notification["user_id"],
                        notification["title"],
                        notification["message"],
                        notification.get("event_type"),
                        notification.get("related_id"),
                        1 if notification.get("read_status") else 0,
                        notification["created_at"],
                    ),
                )
                conn.commit()
                return {**notification, "read_status": bool(notification.get("read_status", False))}
            finally:
                conn.close()

    def list_notifications(
        self,
        user_id: str,
        limit: int = 30,
        cursor: str | None = None,
    ) -> dict[str, Any]:
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC",
                (user_id,),
            ).fetchall()
            items = [self._row_to_dict(r, ("read_status",)) for r in rows]
            return self._paginate([i for i in items if i is not None], limit, cursor)
        finally:
            conn.close()

    def mark_notification_read(self, notification_id: str, user_id: str) -> dict[str, Any] | None:
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    "UPDATE notifications SET read_status = 1 WHERE notification_id = ? AND user_id = ?",
                    (notification_id, user_id),
                )
                conn.commit()
                row = conn.execute(
                    "SELECT * FROM notifications WHERE notification_id = ? AND user_id = ?",
                    (notification_id, user_id),
                ).fetchone()
                return self._row_to_dict(row, ("read_status",))
            finally:
                conn.close()

    def mark_all_notifications_read(self, user_id: str) -> int:
        with self._lock:
            conn = self._connect()
            try:
                cur = conn.execute(
                    "UPDATE notifications SET read_status = 1 WHERE user_id = ? AND read_status = 0",
                    (user_id,),
                )
                conn.commit()
                return cur.rowcount
            finally:
                conn.close()

    # --- Audit Logs & Contact ---
    def create_audit_log(self, log: dict[str, Any]) -> dict[str, Any]:
        details_val = log.get("details")
        if isinstance(details_val, (dict, list)):
            details_str = json.dumps(details_val)
        else:
            details_str = details_val or ""
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO audit_logs (
                        log_id, actor_id, actor_role, action, target_type, target_id, details, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        log["log_id"],
                        log["actor_id"],
                        log["actor_role"],
                        log["action"],
                        log["target_type"],
                        log["target_id"],
                        details_str,
                        log["created_at"],
                    ),
                )
                conn.commit()
                return {**log, "details": details_str}
            finally:
                conn.close()

    def list_audit_logs(self, limit: int = 50, cursor: str | None = None) -> dict[str, Any]:
        conn = self._connect()
        try:
            rows = conn.execute("SELECT * FROM audit_logs ORDER BY created_at DESC").fetchall()
            items = [self._row_to_dict(r) for r in rows]
            return self._paginate([i for i in items if i is not None], limit, cursor)
        finally:
            conn.close()

    def create_contact_message(self, msg: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO contact_messages (
                        message_id, name, email, subject, message, status, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        msg["message_id"],
                        msg["name"],
                        msg["email"],
                        msg["subject"],
                        msg["message"],
                        msg.get("status", "new"),
                        msg["created_at"],
                    ),
                )
                conn.commit()
                return msg
            finally:
                conn.close()

    def list_contact_messages(self, limit: int = 50, cursor: str | None = None) -> dict[str, Any]:
        conn = self._connect()
        try:
            rows = conn.execute("SELECT * FROM contact_messages ORDER BY created_at DESC").fetchall()
            items = [self._row_to_dict(r) for r in rows]
            return self._paginate([i for i in items if i is not None], limit, cursor)
        finally:
            conn.close()
