"""Database seed script creating an admin user and demo patient with 4 improving assessments.

Usage:
    cd backend
    .venv/bin/python -m scripts.seed
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.database import SessionLocal, init_db  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.models import Appointment, Assessment, AuditLog, User  # noqa: E402
from app.services.ml_service import predict_all  # noqa: E402
from app.services.recommendation import generate_preventive_plan  # noqa: E402

SYNTHETIC_SNAPSHOTS: list[dict[str, object]] = [
    {
        "days_ago": 180,
        "source": "ocr",
        "report_filename": "synthetic_report_month_1.pdf",
        "lifestyle": {
            "smoking": "former",
            "activity": "sedentary",
            "diet_type": "veg",
            "alcohol": "occasional",
            "family_history": ["diabetes", "heart"],
        },
        "values": {
            "age": 46.0,
            "sex": 1.0,
            "glucose": 172.0,
            "bmi": 31.8,
            "blood_pressure": 90.0,
            "insulin": 195.0,
            "resting_bp": 152.0,
            "cholesterol": 258.0,
            "fasting_blood_sugar": 1.0,
            "chest_pain_type": 2.0,
            "exercise_angina": 1.0,
            "max_heart_rate": 134.0,
            "blood_urea": 64.0,
            "serum_creatinine": 2.1,
            "sodium": 135.0,
            "potassium": 5.1,
            "hemoglobin": 11.2,
            "hypertension": 1.0,
            "urine_albumin": 2.0,
            "total_bilirubin": 2.6,
            "direct_bilirubin": 1.2,
            "alkaline_phosphatase": 235.0,
            "sgpt": 88.0,
            "sgot": 92.0,
            "total_proteins": 6.3,
            "albumin": 3.2,
        },
    },
    {
        "days_ago": 120,
        "source": "ocr",
        "report_filename": "synthetic_report_month_3.pdf",
        "lifestyle": {
            "smoking": "former",
            "activity": "light",
            "diet_type": "veg",
            "alcohol": "none",
            "family_history": ["diabetes", "heart"],
        },
        "values": {
            "age": 46.0,
            "sex": 1.0,
            "glucose": 146.0,
            "bmi": 29.6,
            "blood_pressure": 84.0,
            "insulin": 150.0,
            "resting_bp": 140.0,
            "cholesterol": 230.0,
            "fasting_blood_sugar": 1.0,
            "chest_pain_type": 2.0,
            "exercise_angina": 0.0,
            "max_heart_rate": 144.0,
            "blood_urea": 48.0,
            "serum_creatinine": 1.6,
            "sodium": 137.0,
            "potassium": 4.7,
            "hemoglobin": 12.1,
            "hypertension": 1.0,
            "urine_albumin": 1.0,
            "total_bilirubin": 1.9,
            "direct_bilirubin": 0.8,
            "alkaline_phosphatase": 185.0,
            "sgpt": 64.0,
            "sgot": 66.0,
            "total_proteins": 6.6,
            "albumin": 3.5,
        },
    },
    {
        "days_ago": 60,
        "source": "manual",
        "report_filename": None,
        "lifestyle": {
            "smoking": "former",
            "activity": "moderate",
            "diet_type": "veg",
            "alcohol": "none",
            "family_history": ["diabetes", "heart"],
        },
        "values": {
            "age": 46.0,
            "sex": 1.0,
            "glucose": 122.0,
            "bmi": 27.8,
            "blood_pressure": 78.0,
            "insulin": 110.0,
            "resting_bp": 128.0,
            "cholesterol": 204.0,
            "fasting_blood_sugar": 1.0,
            "chest_pain_type": 3.0,
            "exercise_angina": 0.0,
            "max_heart_rate": 154.0,
            "blood_urea": 36.0,
            "serum_creatinine": 1.25,
            "sodium": 139.0,
            "potassium": 4.4,
            "hemoglobin": 13.4,
            "hypertension": 0.0,
            "urine_albumin": 0.0,
            "total_bilirubin": 1.3,
            "direct_bilirubin": 0.4,
            "alkaline_phosphatase": 138.0,
            "sgpt": 44.0,
            "sgot": 42.0,
            "total_proteins": 6.9,
            "albumin": 3.9,
        },
    },
    {
        "days_ago": 7,
        "source": "ocr",
        "report_filename": "synthetic_report_month_6.pdf",
        "lifestyle": {
            "smoking": "former",
            "activity": "active",
            "diet_type": "veg",
            "alcohol": "none",
            "family_history": ["diabetes", "heart"],
        },
        "values": {
            "age": 46.0,
            "sex": 1.0,
            "glucose": 98.0,
            "bmi": 25.4,
            "blood_pressure": 74.0,
            "insulin": 78.0,
            "resting_bp": 118.0,
            "cholesterol": 178.0,
            "fasting_blood_sugar": 0.0,
            "chest_pain_type": 3.0,
            "exercise_angina": 0.0,
            "max_heart_rate": 162.0,
            "blood_urea": 26.0,
            "serum_creatinine": 0.95,
            "sodium": 141.0,
            "potassium": 4.2,
            "hemoglobin": 14.4,
            "hypertension": 0.0,
            "urine_albumin": 0.0,
            "total_bilirubin": 0.8,
            "direct_bilirubin": 0.2,
            "alkaline_phosphatase": 96.0,
            "sgpt": 28.0,
            "sgot": 26.0,
            "total_proteins": 7.2,
            "albumin": 4.3,
        },
    },
]


def seed_database() -> None:
    """Create initial admin and demo patient accounts plus synthetic 6-month history."""
    init_db()
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.email == "admin@medrisk.ai").first()
        if admin is None:
            admin = User(
                name="MedRisk Admin",
                email="admin@medrisk.ai",
                hashed_password=hash_password("Admin@1234"),
                role="admin",
                age=35,
                gender="Female",
                language="en",
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)

        demo_patient = db.query(User).filter(User.email == "demo@medrisk.ai").first()
        if demo_patient is None:
            demo_patient = User(
                name="Karthik Raj",
                email="demo@medrisk.ai",
                hashed_password=hash_password("Demo@1234"),
                role="patient",
                age=46,
                gender="Male",
                height_cm=172.0,
                weight_kg=75.0,
                language="en",
            )
            db.add(demo_patient)
            db.commit()
            db.refresh(demo_patient)

        existing_count = (
            db.query(Assessment).filter(Assessment.user_id == demo_patient.id).count()
        )
        if existing_count == 0:
            now = datetime.now(timezone.utc)
            for snap in SYNTHETIC_SNAPSHOTS:
                values = dict(snap["values"])  # type: ignore[arg-type]
                lifestyle = dict(snap["lifestyle"])  # type: ignore[arg-type]
                results = predict_all(values)
                plan = generate_preventive_plan(
                    results,
                    values,
                    lifestyle,
                    language=demo_patient.language,
                )
                created_at = now - timedelta(days=int(snap["days_ago"]))  # type: ignore[arg-type]
                assessment = Assessment(
                    user_id=demo_patient.id,
                    created_at=created_at,
                    source=str(snap["source"]),
                    raw_values=values,
                    verified_values=values,
                    lifestyle=lifestyle,
                    results=results,
                    plan=plan,
                    report_filename=snap["report_filename"],  # type: ignore[arg-type]
                )
                db.add(assessment)
                db.commit()
                db.refresh(assessment)

                summary = ", ".join(
                    f"{k}={v['percentage']}% ({v['level']})"
                    for k, v in results["predictions"].items()
                )
                print(
                    f"[Seed] Created assessment id={assessment.id} "
                    f"({created_at.date()}): {summary}"
                )

            db.add(
                Appointment(
                    user_id=demo_patient.id,
                    doctor_name="Dr. Priya Ramanathan (Demo)",
                    specialty="Diabetologist / Endocrinologist",
                    hospital="Chennai Preventive Care Clinic (Demo)",
                    datetime=now + timedelta(days=10),
                    status="scheduled",
                    is_demo=True,
                )
            )
            db.add(
                AuditLog(
                    user_id=demo_patient.id,
                    action="seed.demo_initialized",
                    resource_type="user",
                    resource_id=demo_patient.id,
                    details={"assessments_seeded": len(SYNTHETIC_SNAPSHOTS)},
                )
            )
            db.commit()
        else:
            print(
                f"[Seed] Demo patient already has {existing_count} assessments; skipping."
            )

        print("[Seed] Ready:")
        print("  Admin: admin@medrisk.ai / Admin@1234")
        print("  Demo Patient: demo@medrisk.ai / Demo@1234")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
