"""Pydantic v2 schemas for authentication and user profile endpoints."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _validate_email(value: str) -> str:
    cleaned = value.strip().lower()
    if not EMAIL_REGEX.match(cleaned):
        raise ValueError("Please provide a valid email address.")
    return cleaned


class RegisterRequest(BaseModel):
    """Payload for registering a new patient account."""

    name: str = Field(..., min_length=2, max_length=120, examples=["Arjun Kumar"])
    email: str = Field(..., max_length=255, examples=["arjun@example.com"])
    password: str = Field(..., min_length=8, max_length=72, examples=["StrongPass123"])
    age: int | None = Field(default=None, ge=1, le=120, examples=[38])
    gender: Literal["Male", "Female", "Other"] | None = Field(default=None, examples=["Male"])
    height_cm: float | None = Field(default=None, ge=50.0, le=250.0, examples=[172.0])
    weight_kg: float | None = Field(default=None, ge=15.0, le=300.0, examples=[74.0])
    language: Literal["en", "ta"] = Field(default="en", examples=["en"])

    @field_validator("email")
    @classmethod
    def check_email(cls, value: str) -> str:
        return _validate_email(value)

    @field_validator("name")
    @classmethod
    def check_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Name must contain at least 2 characters.")
        return cleaned


class LoginRequest(BaseModel):
    """Payload for user login."""

    email: str = Field(..., max_length=255, examples=["demo@medrisk.ai"])
    password: str = Field(..., min_length=1, max_length=72, examples=["Demo@1234"])

    @field_validator("email")
    @classmethod
    def check_email(cls, value: str) -> str:
        return _validate_email(value)


class UserProfileUpdate(BaseModel):
    """Payload for updating the authenticated user's profile."""

    name: str | None = Field(default=None, min_length=2, max_length=120)
    age: int | None = Field(default=None, ge=1, le=120)
    gender: Literal["Male", "Female", "Other"] | None = None
    height_cm: float | None = Field(default=None, ge=50.0, le=250.0)
    weight_kg: float | None = Field(default=None, ge=15.0, le=300.0)
    language: Literal["en", "ta"] | None = None

    @field_validator("name")
    @classmethod
    def check_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Name must contain at least 2 characters.")
        return cleaned


class UserOut(BaseModel):
    """Public user profile representation (excludes hashed_password)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: str
    age: int | None = None
    gender: str | None = None
    height_cm: float | None = None
    weight_kg: float | None = None
    language: str
    created_at: datetime


class TokenResponse(BaseModel):
    """JWT token and authenticated user profile response."""

    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int
    user: UserOut
