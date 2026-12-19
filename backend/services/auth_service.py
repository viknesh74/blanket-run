"""Authentication service supporting Local JWT/PBKDF2 and AWS Cognito."""

from __future__ import annotations

import hashlib
import hmac
import os
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

import boto3
import jwt
from botocore.exceptions import ClientError

from backend.models.domain import (
    AccountStatus,
    LoginRequest,
    RegisterRequest,
    UserRole,
    VerificationStatus,
)
from backend.services.storage_base import StorageRepository
from backend.utils.config import Settings
from backend.utils.errors import ConflictError, ForbiddenError, UnauthorizedError, ValidationError
from backend.utils.security import extract_city, sanitize_user_self, utc_now_iso


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
    return f"pbkdf2_sha256$200000${salt.hex()}${dk.hex()}"


def verify_password(password: str, encoded: str | None) -> bool:
    if not encoded:
        return False
    try:
        algo, iter_str, salt_hex, hash_hex = encoded.split("$")
        if algo != "pbkdf2_sha256":
            return False
        iterations = int(iter_str)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
        derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
        return hmac.compare_digest(derived, expected)
    except Exception:
        return False


class AuthService:
    def __init__(self, repo: StorageRepository, settings: Settings):
        self.repo = repo
        self.settings = settings
        self._jwks_client: jwt.PyJWKClient | None = None

    def _get_jwks_client(self) -> jwt.PyJWKClient:
        if self._jwks_client is None:
            jwks_url = (
                f"https://cognito-idp.{self.settings.aws_region}.amazonaws.com/"
                f"{self.settings.cognito_user_pool_id}/.well-known/jwks.json"
            )
            self._jwks_client = jwt.PyJWKClient(jwks_url)
        return self._jwks_client

    def issue_local_token(self, user: dict[str, Any]) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "sub": user["user_id"],
            "email": user["email"],
            "role": user["role"],
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(hours=24)).timestamp()),
            "iss": "blanket-run-local",
        }
        return jwt.encode(payload, self.settings.jwt_secret, algorithm="HS256")

    def register(self, payload: RegisterRequest, is_demo: bool = False) -> dict[str, Any]:
        if payload.role == UserRole.SHELTER and not (payload.shelter_name and payload.shelter_name.strip()):
            raise ValidationError("Shelter or NGO name is required when registering as a shelter")

        existing = self.repo.get_user_by_email(payload.email)
        if existing:
            raise ConflictError("An account with this email already exists")

        now = utc_now_iso()
        user_id = f"usr_{uuid.uuid4().hex[:12]}"
        verification_status = (
            VerificationStatus.PENDING.value if payload.role == UserRole.SHELTER else None
        )

        token: str | None = None
        if self.settings.auth_mode == "cognito" and self.settings.cognito_app_client_id:
            cognito = boto3.client("cognito-idp", region_name=self.settings.aws_region)
            try:
                resp = cognito.sign_up(
                    ClientId=self.settings.cognito_app_client_id,
                    Username=payload.email,
                    Password=payload.password,
                    UserAttributes=[
                        {"Name": "email", "Value": payload.email},
                        {"Name": "name", "Value": payload.name},
                        {"Name": "custom:role", "Value": payload.role.value},
                    ],
                )
                user_id = resp.get("UserSub", user_id)
                if self.settings.cognito_user_pool_id:
                    try:
                        cognito.admin_confirm_sign_up(
                            UserPoolId=self.settings.cognito_user_pool_id,
                            Username=payload.email,
                        )
                    except ClientError:
                        pass
                    try:
                        cognito.admin_add_user_to_group(
                            UserPoolId=self.settings.cognito_user_pool_id,
                            Username=payload.email,
                            GroupName=payload.role.value,
                        )
                    except ClientError:
                        pass
                try:
                    auth_resp = cognito.initiate_auth(
                        ClientId=self.settings.cognito_app_client_id,
                        AuthFlow="USER_PASSWORD_AUTH",
                        AuthParameters={"USERNAME": payload.email, "PASSWORD": payload.password},
                    )
                    token = auth_resp["AuthenticationResult"]["IdToken"]
                except ClientError:
                    token = None
            except ClientError as exc:
                msg = exc.response.get("Error", {}).get("Message", "Cognito registration failed")
                raise ValidationError(msg) from exc

        user_doc = {
            "user_id": user_id,
            "email": payload.email,
            "name": payload.name,
            "role": payload.role.value,
            "phone": payload.phone,
            "address": payload.address,
            "city": extract_city(payload.address, payload.city),
            "shelter_name": payload.shelter_name,
            "registration_number": payload.registration_number,
            "verification_status": verification_status,
            "vehicle_type": payload.vehicle_type,
            "availability": payload.availability,
            "account_status": AccountStatus.ACTIVE.value,
            "password_hash": None if self.settings.auth_mode == "cognito" else hash_password(payload.password),
            "is_demo": is_demo,
            "created_at": now,
            "updated_at": now,
        }
        created_user = self.repo.create_user(user_doc)
        if self.settings.auth_mode != "cognito":
            token = self.issue_local_token(created_user)
        return {
            "user": sanitize_user_self(created_user),
            "token": token,
            "auth_mode": self.settings.auth_mode,
        }

    def login(self, payload: LoginRequest) -> dict[str, Any]:
        if self.settings.auth_mode == "cognito" and self.settings.cognito_app_client_id:
            cognito = boto3.client("cognito-idp", region_name=self.settings.aws_region)
            try:
                auth_resp = cognito.initiate_auth(
                    ClientId=self.settings.cognito_app_client_id,
                    AuthFlow="USER_PASSWORD_AUTH",
                    AuthParameters={"USERNAME": payload.email, "PASSWORD": payload.password},
                )
                id_token = auth_resp["AuthenticationResult"]["IdToken"]
                user = self.repo.get_user_by_email(payload.email)
                if not user:
                    raise UnauthorizedError("User profile not found in DynamoDB")
                if user.get("account_status") != AccountStatus.ACTIVE.value:
                    raise ForbiddenError("Account has been suspended. Please contact support.")
                return {
                    "user": sanitize_user_self(user),
                    "token": id_token,
                    "auth_mode": "cognito",
                }
            except ClientError as exc:
                msg = exc.response.get("Error", {}).get("Message", "Invalid credentials")
                raise UnauthorizedError(msg) from exc

        user = self.repo.get_user_by_email(payload.email)
        if not user or not verify_password(payload.password, user.get("password_hash")):
            raise UnauthorizedError("Invalid email or password")
        if user.get("account_status") != AccountStatus.ACTIVE.value:
            raise ForbiddenError("Account has been suspended. Please contact support.")

        token = self.issue_local_token(user)
        return {
            "user": sanitize_user_self(user),
            "token": token,
            "auth_mode": "local",
        }

    def authenticate_token(self, auth_header: str | None) -> dict[str, Any]:
        if not auth_header or not auth_header.startswith("Bearer "):
            raise UnauthorizedError("Missing or invalid Authorization header")
        token = auth_header.split(" ", 1)[1].strip()
        if not token:
            raise UnauthorizedError("Empty bearer token")

        if self.settings.auth_mode == "cognito" and self.settings.cognito_user_pool_id:
            try:
                jwks_client = self._get_jwks_client()
                signing_key = jwks_client.get_signing_key_from_jwt(token)
                claims = jwt.decode(
                    token,
                    signing_key.key,
                    algorithms=["RS256"],
                    audience=self.settings.cognito_app_client_id or None,
                    issuer=(
                        f"https://cognito-idp.{self.settings.aws_region}.amazonaws.com/"
                        f"{self.settings.cognito_user_pool_id}"
                    ),
                    options={"verify_aud": bool(self.settings.cognito_app_client_id)},
                )
            except Exception as exc:
                raise UnauthorizedError("Invalid or expired Cognito token") from exc
            user = self.repo.get_user_by_id(claims.get("sub", "")) or (
                self.repo.get_user_by_email(claims["email"]) if claims.get("email") else None
            )
        else:
            try:
                claims = jwt.decode(token, self.settings.jwt_secret, algorithms=["HS256"])
            except jwt.ExpiredSignatureError as exc:
                raise UnauthorizedError("Session expired. Please log in again.") from exc
            except jwt.InvalidTokenError as exc:
                raise UnauthorizedError("Invalid authentication token") from exc
            user = self.repo.get_user_by_id(claims.get("sub", ""))

        if not user:
            raise UnauthorizedError("Authenticated user no longer exists")
        if user.get("account_status") != AccountStatus.ACTIVE.value:
            raise ForbiddenError("Account is suspended")
        return user
