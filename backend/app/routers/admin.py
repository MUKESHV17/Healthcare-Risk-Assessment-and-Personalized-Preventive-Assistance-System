"""Admin-only platform statistics and user listing routes."""

from __future__ import annotations

from collections import defaultdict
from datetime import timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_admin
from app.models.assessment import Assessment
from app.models.audit_log import AuditLog
from app.models.user import User
from app.schemas.admin import (
    AdminStatsResponse,
    AdminUserSummary,
    WeeklyAssessmentBucket,
)
from app.services.ml_service import SUPPORTED_DISEASES

router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(require_admin)],
)


@router.get(
    "/stats",
    response_model=AdminStatsResponse,
    summary="Get aggregate user, assessment, and risk distribution metrics (Admin only)",
)
def get_admin_stats(db: Session = Depends(get_db)) -> AdminStatsResponse:
    """Return system-wide aggregate counts, weekly activity, and risk distribution per disease."""
    user_count = db.query(func.count(User.id)).scalar() or 0
    patient_count = (
        db.query(func.count(User.id)).filter(User.role == "patient").scalar() or 0
    )
    admin_count = (
        db.query(func.count(User.id)).filter(User.role == "admin").scalar() or 0
    )
    assessment_count = db.query(func.count(Assessment.id)).scalar() or 0
    audit_log_count = db.query(func.count(AuditLog.id)).scalar() or 0

    risk_distribution: dict[str, dict[str, int]] = {
        disease: {"Low": 0, "Moderate": 0, "High": 0}
        for disease in SUPPORTED_DISEASES
    }
    weekly_counts: dict[str, int] = defaultdict(int)
    high_risk_count = 0

    assessments = db.query(Assessment).order_by(Assessment.created_at.asc()).all()
    for row in assessments:
        preds = (row.results or {}).get("predictions", {})
        has_high = False
        for disease in SUPPORTED_DISEASES:
            if disease in preds:
                level = preds[disease].get("level")
                if level in risk_distribution[disease]:
                    risk_distribution[disease][level] += 1
                    if level == "High":
                        has_high = True
        if has_high:
            high_risk_count += 1

        if row.created_at is not None:
            week_start_dt = row.created_at.date() - timedelta(days=row.created_at.weekday())
            weekly_counts[week_start_dt.isoformat()] += 1

    assessments_per_week = []
    for week_iso in sorted(weekly_counts.keys()):
        from datetime import date

        d = date.fromisoformat(week_iso)
        assessments_per_week.append(
            WeeklyAssessmentBucket(
                week_start=week_iso,
                week_label=d.strftime("%d %b"),
                count=weekly_counts[week_iso],
            )
        )

    return AdminStatsResponse(
        user_count=int(user_count),
        patient_count=int(patient_count),
        admin_count=int(admin_count),
        assessment_count=int(assessment_count),
        high_risk_count=high_risk_count,
        risk_distribution=risk_distribution,
        assessments_per_week=assessments_per_week,
        audit_log_count=int(audit_log_count),
    )


@router.get(
    "/users",
    response_model=list[AdminUserSummary],
    summary="List registered users and their assessment counts (Admin only)",
)
def list_users(db: Session = Depends(get_db)) -> list[AdminUserSummary]:
    """Return all users (without password hashes) along with assessment counts."""
    rows = (
        db.query(User, func.count(Assessment.id).label("assessment_count"))
        .outerjoin(Assessment, Assessment.user_id == User.id)
        .group_by(User.id)
        .order_by(User.created_at.desc(), User.id.asc())
        .all()
    )
    return [
        AdminUserSummary(
            id=user.id,
            name=user.name,
            email=user.email,
            role=user.role,
            age=user.age,
            gender=user.gender,
            language=user.language,
            created_at=user.created_at,
            assessment_count=int(count),
        )
        for user, count in rows
    ]
