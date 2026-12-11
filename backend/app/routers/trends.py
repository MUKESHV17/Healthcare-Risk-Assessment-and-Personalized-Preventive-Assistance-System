"""Longitudinal biomarker and disease risk trends route."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.rate_limit import api_rate_limiter
from app.core.security import get_current_user
from app.models.assessment import Assessment
from app.models.user import User
from app.schemas.assessment import TrendsResponse
from app.services.ml_service import SUPPORTED_DISEASES

router = APIRouter(
    tags=["Trends"],
    dependencies=[Depends(api_rate_limiter)],
)


@router.get(
    "/trends",
    response_model=TrendsResponse,
    summary="Get time-series risk and lab trends for the logged-in user",
)
def get_my_trends(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TrendsResponse:
    """Return chronological time series per disease risk and per lab biomarker."""
    assessments = (
        db.query(Assessment)
        .filter(Assessment.user_id == current_user.id)
        .order_by(Assessment.created_at.asc(), Assessment.id.asc())
        .all()
    )

    risk_series: dict[str, list[dict[str, Any]]] = {d: [] for d in SUPPORTED_DISEASES}
    lab_series: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for row in assessments:
        iso_date = row.created_at.isoformat()
        preds = row.results.get("predictions", {})
        for disease in SUPPORTED_DISEASES:
            if disease in preds:
                entry = preds[disease]
                risk_series[disease].append(
                    {
                        "assessment_id": row.id,
                        "date": iso_date,
                        "probability": float(entry["probability"]),
                        "percentage": float(entry["percentage"]),
                        "level": entry["level"],
                    }
                )

        for lab, val in (row.verified_values or {}).items():
            if isinstance(val, (int, float)):
                lab_series[lab].append(
                    {
                        "assessment_id": row.id,
                        "date": iso_date,
                        "value": float(val),
                    }
                )

    overall_summary: dict[str, dict[str, Any]] = {}
    for disease, points in risk_series.items():
        if len(points) >= 2:
            first_prob = points[0]["probability"]
            last_prob = points[-1]["probability"]
            delta_prob = round(last_prob - first_prob, 4)
            if delta_prob < -0.01:
                status = "improved"
            elif delta_prob > 0.01:
                status = "worsened"
            else:
                status = "same"
            overall_summary[disease] = {
                "earliest_percentage": points[0]["percentage"],
                "latest_percentage": points[-1]["percentage"],
                "delta_percentage": round((last_prob - first_prob) * 100.0, 1),
                "status": status,
            }
        elif len(points) == 1:
            overall_summary[disease] = {
                "earliest_percentage": points[0]["percentage"],
                "latest_percentage": points[0]["percentage"],
                "delta_percentage": 0.0,
                "status": "baseline_only",
            }

    return TrendsResponse(
        assessments_count=len(assessments),
        risk_series=risk_series,
        lab_series=dict(lab_series),
        overall_summary=overall_summary,
    )
