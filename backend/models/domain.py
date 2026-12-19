"""Domain constants, enums, and Pydantic validation schemas for Blanket Run."""

from __future__ import annotations

import re
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class UserRole(str, Enum):
    DONOR = "donor"
    SHELTER = "shelter"
    VOLUNTEER = "volunteer"
    ADMIN = "admin"


class AccountStatus(str, Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"


class VerificationStatus(str, Enum):
    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"


class ItemCategory(str, Enum):
    BLANKETS = "Blankets"
    JACKETS = "Jackets"
    SWEATERS = "Sweaters"
    WINTER_CLOTHING = "Winter clothing"
    OTHER_ESSENTIALS = "Other winter essentials"


class ItemCondition(str, Enum):
    NEW = "New"
    LIKE_NEW = "Like New"
    GENTLY_USED = "Gently Used"
    GOOD = "Good"


class UrgencyLevel(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class MatchStatus(str, Enum):
    PENDING = "Pending"
    MATCHED = "Matched"
    PICKUP_ASSIGNED = "Pickup Assigned"
    COLLECTED = "Collected"
    IN_TRANSIT = "In Transit"
    DELIVERED = "Delivered"
    CANCELLED = "Cancelled"


class PickupStatus(str, Enum):
    ASSIGNED = "assigned"
    COLLECTED = "collected"
    CANCELLED = "cancelled"


class DeliveryStatus(str, Enum):
    PENDING = "pending"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


URGENCY_WEIGHTS = {
    UrgencyLevel.CRITICAL.value: 4,
    UrgencyLevel.HIGH.value: 3,
    UrgencyLevel.MEDIUM.value: 2,
    UrgencyLevel.LOW.value: 1,
}

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_REGEX = re.compile(r"^[0-9+\-\s().]{7,20}$")
HTML_TAG_REGEX = re.compile(r"<[^>]+>")


def clean_text(value: str, max_len: int = 500) -> str:
    """Strip unsafe markup tags and control characters from user input."""
    if not isinstance(value, str):
        raise ValueError("Expected text value")
    cleaned = HTML_TAG_REGEX.sub("", value)
    cleaned = "".join(ch for ch in cleaned if ch == "\n" or ord(ch) >= 32)
    cleaned = cleaned.strip()
    if len(cleaned) > max_len:
        raise ValueError(f"Text must not exceed {max_len} characters")
    return cleaned


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=160)
    password: str = Field(..., min_length=8, max_length=128)
    role: UserRole
    phone: str = Field(..., min_length=7, max_length=20)
    address: str = Field(..., min_length=4, max_length=250)
    city: Optional[str] = Field(default=None, max_length=80)
    shelter_name: Optional[str] = Field(default=None, max_length=140)
    registration_number: Optional[str] = Field(default=None, max_length=80)
    vehicle_type: Optional[str] = Field(default=None, max_length=60)
    availability: Optional[str] = Field(default=None, max_length=120)

    @field_validator("role")
    @classmethod
    def disallow_public_admin(cls, value: UserRole) -> UserRole:
        if value == UserRole.ADMIN:
            raise ValueError("Admin accounts cannot be self-registered")
        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        normalized = value.strip().lower()
        if not EMAIL_REGEX.match(normalized):
            raise ValueError("Invalid email address format")
        return normalized

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        trimmed = value.strip()
        if not PHONE_REGEX.match(trimmed):
            raise ValueError("Invalid phone number format")
        return trimmed

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not any(c.isalpha() for c in value) or not any(c.isdigit() for c in value):
            raise ValueError("Password must include at least one letter and one number")
        return value

    @field_validator("name", "address", "city", "shelter_name", "registration_number", "vehicle_type", "availability")
    @classmethod
    def sanitize_strings(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        return clean_text(value, 250)


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=160)
    password: str = Field(..., min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        normalized = value.strip().lower()
        if not EMAIL_REGEX.match(normalized):
            raise ValueError("Invalid email address")
        return normalized


class UpdateProfileRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    phone: Optional[str] = Field(default=None, min_length=7, max_length=20)
    address: Optional[str] = Field(default=None, min_length=4, max_length=250)
    city: Optional[str] = Field(default=None, max_length=80)
    shelter_name: Optional[str] = Field(default=None, max_length=140)
    registration_number: Optional[str] = Field(default=None, max_length=80)
    vehicle_type: Optional[str] = Field(default=None, max_length=60)
    availability: Optional[str] = Field(default=None, max_length=120)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        trimmed = value.strip()
        if not PHONE_REGEX.match(trimmed):
            raise ValueError("Invalid phone number format")
        return trimmed

    @field_validator("name", "address", "city", "shelter_name", "registration_number", "vehicle_type", "availability")
    @classmethod
    def sanitize_fields(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        return clean_text(value, 250)


class CreateDonationRequest(BaseModel):
    category: ItemCategory
    quantity: int = Field(..., ge=1, le=10000)
    condition: ItemCondition
    pickup_location: str = Field(..., min_length=4, max_length=250)
    pickup_city: Optional[str] = Field(default=None, max_length=80)
    notes: Optional[str] = Field(default="", max_length=500)
    image_url: Optional[str] = Field(default=None, max_length=500)
    auto_match: bool = Field(default=True)
    preferred_request_id: Optional[str] = Field(default=None, max_length=80)

    @field_validator("pickup_location", "pickup_city", "notes")
    @classmethod
    def sanitize_text(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        return clean_text(value, 500)


class UpdateDonationRequest(BaseModel):
    quantity: Optional[int] = Field(default=None, ge=1, le=10000)
    condition: Optional[ItemCondition] = None
    pickup_location: Optional[str] = Field(default=None, min_length=4, max_length=250)
    pickup_city: Optional[str] = Field(default=None, max_length=80)
    notes: Optional[str] = Field(default=None, max_length=500)
    image_url: Optional[str] = Field(default=None, max_length=500)

    @field_validator("pickup_location", "pickup_city", "notes")
    @classmethod
    def sanitize_text(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        return clean_text(value, 500)


class CreateShelterRequestModel(BaseModel):
    category: ItemCategory
    requested_quantity: int = Field(..., ge=1, le=10000)
    urgency: UrgencyLevel
    delivery_location: str = Field(..., min_length=4, max_length=250)
    delivery_city: Optional[str] = Field(default=None, max_length=80)
    contact_name: str = Field(..., min_length=2, max_length=100)
    contact_phone: str = Field(..., min_length=7, max_length=20)
    notes: Optional[str] = Field(default="", max_length=500)
    auto_match: bool = Field(default=True)

    @field_validator("contact_phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        trimmed = value.strip()
        if not PHONE_REGEX.match(trimmed):
            raise ValueError("Invalid contact phone number")
        return trimmed

    @field_validator("delivery_location", "delivery_city", "contact_name", "notes")
    @classmethod
    def sanitize_text(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        return clean_text(value, 500)


class UpdateShelterRequestModel(BaseModel):
    requested_quantity: Optional[int] = Field(default=None, ge=1, le=10000)
    urgency: Optional[UrgencyLevel] = None
    delivery_location: Optional[str] = Field(default=None, min_length=4, max_length=250)
    delivery_city: Optional[str] = Field(default=None, max_length=80)
    contact_name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    contact_phone: Optional[str] = Field(default=None, min_length=7, max_length=20)
    notes: Optional[str] = Field(default=None, max_length=500)

    @field_validator("contact_phone")
    @classmethod
    def validate_phone(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        trimmed = value.strip()
        if not PHONE_REGEX.match(trimmed):
            raise ValueError("Invalid contact phone number")
        return trimmed

    @field_validator("delivery_location", "delivery_city", "contact_name", "notes")
    @classmethod
    def sanitize_text(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        return clean_text(value, 500)


class AllocateMatchRequest(BaseModel):
    donation_id: str = Field(..., min_length=3, max_length=80)
    request_id: str = Field(..., min_length=3, max_length=80)
    quantity: Optional[int] = Field(default=None, ge=1, le=10000)


class RunMatchingRequest(BaseModel):
    category: Optional[ItemCategory] = None
    request_id: Optional[str] = Field(default=None, max_length=80)
    donation_id: Optional[str] = Field(default=None, max_length=80)


class VolunteerStatusUpdateRequest(BaseModel):
    status: str = Field(..., min_length=3, max_length=40)
    notes: Optional[str] = Field(default=None, max_length=400)
    proof_image_url: Optional[str] = Field(default=None, max_length=500)

    @field_validator("notes")
    @classmethod
    def sanitize_notes(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        return clean_text(value, 400)


class AdminUserUpdateRequest(BaseModel):
    account_status: Optional[AccountStatus] = None
    verification_status: Optional[VerificationStatus] = None
    reason: Optional[str] = Field(default="", max_length=300)

    @field_validator("reason")
    @classmethod
    def sanitize_reason(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        return clean_text(value, 300)


class ContactMessageRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=160)
    subject: str = Field(..., min_length=3, max_length=140)
    message: str = Field(..., min_length=10, max_length=2000)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        normalized = value.strip().lower()
        if not EMAIL_REGEX.match(normalized):
            raise ValueError("Invalid email address")
        return normalized

    @field_validator("name", "subject", "message")
    @classmethod
    def sanitize_text(cls, value: str) -> str:
        return clean_text(value, 2000)
