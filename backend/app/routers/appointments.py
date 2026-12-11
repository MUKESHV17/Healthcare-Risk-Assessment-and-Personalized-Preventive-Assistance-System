"""Demo doctor directory and appointment booking endpoints."""

from __future__ import annotations

import datetime as dt
import json
from functools import lru_cache
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.core.config import BACKEND_DIR
from app.core.database import get_db
from app.core.rate_limit import api_rate_limiter
from app.core.security import get_current_user
from app.models.appointment import Appointment
from app.models.user import User

DOCTORS_PATH = BACKEND_DIR / "app" / "data" / "sample_doctors.json"
DEMO_BADGE = "DEMO – sample doctors, no real appointment is made"

router = APIRouter(
    prefix="/appointments",
    tags=["Demo Appointments"],
    dependencies=[Depends(api_rate_limiter)],
)


@lru_cache(maxsize=1)
def _load_sample_doctors() -> dict:
    return json.loads(DOCTORS_PATH.read_text(encoding="utf-8"))


class CreateDemoAppointmentRequest(BaseModel):
    doctor_name: str = Field(..., min_length=2, max_length=120)
    specialty: str = Field(..., min_length=2, max_length=100)
    hospital: str = Field(..., min_length=2, max_length=200)
    datetime: dt.datetime


class UpdateDemoAppointmentRequest(BaseModel):
    datetime: dt.datetime | None = None
    status: Literal["scheduled", "cancelled", "completed"] | None = None


class AppointmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    doctor_name: str
    specialty: str
    hospital: str
    datetime: dt.datetime
    status: str
    is_demo: bool


@router.get("/doctors", summary="List fictional sample doctors for demo booking")
def list_sample_doctors(
    specialty: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
) -> dict:
    """Return fictional sample doctors optionally filtered by specialty."""
    _ = current_user
    data = _load_sample_doctors()
    doctors = data["doctors"]
    if specialty and specialty.strip() and specialty.strip().lower() != "all":
        needle = specialty.strip().lower()
        doctors = [
            d
            for d in doctors
            if needle in d["specialty"].lower() or d["specialty"].lower() in needle
        ]
    return {
        "demo_badge": DEMO_BADGE,
        "doctors": doctors,
    }


@router.get("", response_model=list[AppointmentOut], summary="List user's demo appointments")
def list_my_appointments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[AppointmentOut]:
    rows = (
        db.query(Appointment)
        .filter(Appointment.user_id == current_user.id)
        .order_by(Appointment.datetime.desc())
        .all()
    )
    return [AppointmentOut.model_validate(r) for r in rows]


@router.post(
    "",
    response_model=AppointmentOut,
    status_code=status.HTTP_201_CREATED,
    summary="Book a demo doctor appointment (always is_demo=True)",
)
def create_demo_appointment(
    payload: CreateDemoAppointmentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AppointmentOut:
    record = Appointment(
        user_id=current_user.id,
        doctor_name=payload.doctor_name,
        specialty=payload.specialty,
        hospital=payload.hospital,
        datetime=payload.datetime,
        status="scheduled",
        is_demo=True,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return AppointmentOut.model_validate(record)


@router.patch(
    "/{appointment_id}",
    response_model=AppointmentOut,
    summary="Reschedule or cancel a demo appointment",
)
def update_demo_appointment(
    appointment_id: int,
    payload: UpdateDemoAppointmentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AppointmentOut:
    record = (
        db.query(Appointment)
        .filter(Appointment.id == appointment_id, Appointment.user_id == current_user.id)
        .first()
    )
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Appointment {appointment_id} was not found.",
        )

    if payload.datetime is not None:
        record.datetime = payload.datetime
    if payload.status is not None:
        record.status = payload.status

    db.add(record)
    db.commit()
    db.refresh(record)
    return AppointmentOut.model_validate(record)
