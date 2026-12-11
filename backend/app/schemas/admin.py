"""Pydantic v2 schemas for admin endpoints."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AdminUserSummary(BaseModel):
    """Admin view of a user without sensitive credentials."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: str
    age: int | None = None
    gender: str | None = None
    language: str
    created_at: datetime
    assessment_count: int


class WeeklyAssessmentBucket(BaseModel):
    """Aggregate assessment volume for a calendar week."""

    week_start: str
    week_label: str
    count: int


class AdminStatsResponse(BaseModel):
    """Aggregate platform statistics for administrators."""

    user_count: int
    patient_count: int
    admin_count: int
    assessment_count: int
    high_risk_count: int = 0
    risk_distribution: dict[str, dict[str, int]]
    assessments_per_week: list[WeeklyAssessmentBucket] = []
    audit_log_count: int
    disclaimer: str = "This is a screening aid, not a diagnosis."
