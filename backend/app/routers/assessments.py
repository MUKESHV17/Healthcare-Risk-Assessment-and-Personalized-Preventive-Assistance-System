"""Assessment prediction, what-if simulation, comparison, and history routes."""

from __future__ import annotations

from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.rate_limit import api_rate_limiter
from app.core.security import get_current_user
from app.models.assessment import Assessment
from app.models.user import User
from app.schemas.auth import UserOut
from app.schemas.assessment import (
    AssessmentOut,
    CompareResponse,
    DeleteResponse,
    PredictRequest,
    WhatIfDiseaseDelta,
    WhatIfRequest,
    WhatIfResponse,
)
from app.services.audit import log_audit_event
from app.services.ml_service import SUPPORTED_DISEASES, predict_all
from app.services.pdf_service import generate_assessment_pdf
from app.services.recommendation import generate_preventive_plan, run_what_if

router = APIRouter(
    prefix="/assessments",
    tags=["Assessments"],
    dependencies=[Depends(api_rate_limiter)],
)

RISK_DELTA_EPSILON = 0.01  # 1 percentage point threshold for improved/worsened


def _hydrate_user_context(features: dict[str, float], user: User) -> dict[str, float]:
    """Fill age, sex, and BMI from user profile when omitted in lab payload."""
    enriched = dict(features)
    if "age" not in enriched and user.age is not None:
        enriched["age"] = float(user.age)
    if "sex" not in enriched and user.gender in {"Male", "Female"}:
        enriched["sex"] = 1.0 if user.gender == "Male" else 0.0
    if "bmi" not in enriched and user.height_cm and user.weight_kg:
        height_m = user.height_cm / 100.0
        if height_m > 0:
            enriched["bmi"] = round(user.weight_kg / (height_m * height_m), 2)
    return enriched


def _get_owned_assessment(db: Session, assessment_id: int, user_id: int) -> Assessment:
    """Fetch an assessment strictly scoped to the owning user."""
    record = (
        db.query(Assessment)
        .filter(Assessment.id == assessment_id, Assessment.user_id == user_id)
        .first()
    )
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Assessment {assessment_id} was not found.",
        )
    return record


def _classify_delta(before_prob: float, after_prob: float) -> str:
    diff = after_prob - before_prob
    if diff < -RISK_DELTA_EPSILON:
        return "improved"
    if diff > RISK_DELTA_EPSILON:
        return "worsened"
    return "same"


@router.post(
    "/predict",
    response_model=AssessmentOut,
    status_code=status.HTTP_201_CREATED,
    summary="Run multi-disease screening prediction and save assessment",
)
def predict_and_save(
    payload: PredictRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AssessmentOut:
    """Run ML risk prediction + preventive plan and persist the assessment."""
    verified_dict = _hydrate_user_context(
        payload.verified_values.to_feature_dict(),
        current_user,
    )
    if not verified_dict:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="At least one valid biomarker set must be provided.",
        )

    results = predict_all(verified_dict)
    if results["predicted_count"] == 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "message": "Not enough required biomarkers to predict any disease.",
                "not_predicted": results["not_predicted"],
            },
        )

    lifestyle_dict = payload.lifestyle.model_dump()
    plan = generate_preventive_plan(
        results,
        verified_dict,
        lifestyle_dict,
        language=current_user.language,
        user_profile={
            "age": current_user.age,
            "gender": current_user.gender,
            "height_cm": current_user.height_cm,
            "weight_kg": current_user.weight_kg,
        },
    )

    assessment = Assessment(
        user_id=current_user.id,
        source=payload.source,
        raw_values=payload.raw_values if payload.raw_values is not None else verified_dict,
        verified_values=verified_dict,
        lifestyle=lifestyle_dict,
        results=results,
        plan=plan,
        report_filename=payload.report_filename,
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    log_audit_event(
        db,
        user_id=current_user.id,
        action="assessment.create",
        resource_type="assessment",
        resource_id=assessment.id,
        details={
            "source": assessment.source,
            "predicted_diseases": sorted(results["predictions"].keys()),
        },
    )

    return AssessmentOut.model_validate(assessment)


@router.post(
    "/whatif",
    response_model=WhatIfResponse,
    summary="Simulate modified biomarkers on an existing assessment without saving",
)
def simulate_what_if(
    payload: WhatIfRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WhatIfResponse:
    """Re-run ML inference with overridden biomarkers without persisting a new record."""
    base = _get_owned_assessment(db, payload.assessment_id, current_user.id)

    whatif_out = run_what_if(
        base.verified_values,
        payload.modified_values.to_feature_dict(),
        base_predictions=base.results,
    )

    disease_deltas = {
        disease: WhatIfDiseaseDelta(**entry)
        for disease, entry in whatif_out["diseases"].items()
    }

    return WhatIfResponse(
        assessment_id=base.id,
        simulated_values=whatif_out["simulated_values"],
        diseases=disease_deltas,
        not_predicted=whatif_out["not_predicted"],
        saved=False,
    )


@router.get(
    "/compare",
    response_model=CompareResponse,
    summary="Compare two assessments (a -> b) for risk and lab value changes",
)
def compare_assessments(
    a: int = Query(..., ge=1, description="Baseline assessment ID"),
    b: int = Query(..., ge=1, description="Follow-up assessment ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CompareResponse:
    """Compare two user-owned assessments to identify improved or worsened risks and labs."""
    assessment_a = _get_owned_assessment(db, a, current_user.id)
    assessment_b = _get_owned_assessment(db, b, current_user.id)

    preds_a = assessment_a.results.get("predictions", {})
    preds_b = assessment_b.results.get("predictions", {})

    disease_changes: dict[str, dict[str, Any]] = {}
    for disease in SUPPORTED_DISEASES:
        pa = preds_a.get(disease)
        pb = preds_b.get(disease)
        if pa is None or pb is None:
            continue
        prob_a = float(pa["probability"])
        prob_b = float(pb["probability"])
        delta_prob = round(prob_b - prob_a, 4)
        disease_changes[disease] = {
            "display_name": pb["display_name"],
            "before_probability": prob_a,
            "after_probability": prob_b,
            "before_percentage": float(pa["percentage"]),
            "after_percentage": float(pb["percentage"]),
            "delta_probability": delta_prob,
            "delta_percentage": round((prob_b - prob_a) * 100.0, 1),
            "before_level": pa["level"],
            "after_level": pb["level"],
            "status": _classify_delta(prob_a, prob_b),
        }

    vals_a = assessment_a.verified_values or {}
    vals_b = assessment_b.verified_values or {}
    all_labs = sorted(set(vals_a.keys()) | set(vals_b.keys()))
    lab_changes: dict[str, dict[str, Any]] = {}
    for lab in all_labs:
        va = vals_a.get(lab)
        vb = vals_b.get(lab)
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            delta = round(float(vb) - float(va), 4)
            pct = round((delta / float(va)) * 100.0, 1) if float(va) != 0 else None
            direction = (
                "increased" if delta > 0 else ("decreased" if delta < 0 else "unchanged")
            )
            lab_changes[lab] = {
                "before": float(va),
                "after": float(vb),
                "delta": delta,
                "percent_change": pct,
                "direction": direction,
            }
        else:
            lab_changes[lab] = {
                "before": va,
                "after": vb,
                "delta": None,
                "percent_change": None,
                "direction": "unavailable",
            }

    return CompareResponse(
        assessment_a={
            "id": assessment_a.id,
            "created_at": assessment_a.created_at,
            "source": assessment_a.source,
        },
        assessment_b={
            "id": assessment_b.id,
            "created_at": assessment_b.created_at,
            "source": assessment_b.source,
        },
        disease_changes=disease_changes,
        lab_changes=lab_changes,
    )


@router.get(
    "",
    response_model=list[AssessmentOut],
    summary="List assessment history for the logged-in user",
)
def list_my_assessments(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[AssessmentOut]:
    """Return assessments belonging exclusively to the authenticated user (newest first)."""
    rows = (
        db.query(Assessment)
        .filter(Assessment.user_id == current_user.id)
        .order_by(Assessment.created_at.desc(), Assessment.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [AssessmentOut.model_validate(row) for row in rows]


@router.get(
    "/{assessment_id}",
    response_model=AssessmentOut,
    summary="Get a single assessment by ID",
)
def get_assessment(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AssessmentOut:
    """Return a specific assessment belonging to the authenticated user."""
    record = _get_owned_assessment(db, assessment_id, current_user.id)
    return AssessmentOut.model_validate(record)


@router.get(
    "/{assessment_id}/report",
    summary="Download a branded bilingual PDF screening report",
)
def download_assessment_report_pdf(
    assessment_id: int,
    lang: Literal["en", "ta"] = Query(default="en", description="Report language ('en' or 'ta')"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Generate and return a multi-page branded PDF report for the owned assessment."""
    record = _get_owned_assessment(db, assessment_id, current_user.id)
    history_records = (
        db.query(Assessment)
        .filter(
            Assessment.user_id == current_user.id,
            Assessment.created_at <= record.created_at,
        )
        .order_by(Assessment.created_at.asc(), Assessment.id.asc())
        .all()
    )

    assessment_dict = AssessmentOut.model_validate(record).model_dump()
    user_dict = UserOut.model_validate(current_user).model_dump()
    history_list = [AssessmentOut.model_validate(item).model_dump() for item in history_records]

    pdf_bytes = generate_assessment_pdf(
        assessment=assessment_dict,
        user=user_dict,
        history_rows=history_list,
        lang=lang,
    )

    log_audit_event(
        db,
        user_id=current_user.id,
        action="assessment.report_pdf",
        resource_type="assessment",
        resource_id=assessment_id,
        details={"lang": lang},
    )

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="medrisk_report_{assessment_id}_{lang}.pdf"'
        },
    )


@router.delete(
    "/{assessment_id}",
    response_model=DeleteResponse,
    summary="Delete a user-owned assessment",
)
def delete_assessment(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DeleteResponse:
    """Delete an assessment belonging to the authenticated user."""
    record = _get_owned_assessment(db, assessment_id, current_user.id)
    db.delete(record)
    db.commit()

    log_audit_event(
        db,
        user_id=current_user.id,
        action="assessment.delete",
        resource_type="assessment",
        resource_id=assessment_id,
    )

    return DeleteResponse(deleted=True, id=assessment_id)
