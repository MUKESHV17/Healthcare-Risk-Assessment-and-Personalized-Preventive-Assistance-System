"""Phase 11 security, privacy account deletion, model reference, and admin weekly stats tests."""

from __future__ import annotations

from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.database import Base, get_db
from app.core.rate_limit import api_rate_limiter, auth_rate_limiter
from app.core.security import hash_password
from app.main import app
from app.models.user import User

SAMPLE_VALID_VALUES = {
    "age": 54,
    "sex": "Male",
    "glucose": 172,
    "bmi": 31.4,
    "blood_pressure": 90,
    "resting_bp": 152,
    "cholesterol": 258,
    "chest_pain_type": 2,
    "exercise_angina": 1,
    "max_heart_rate": 130,
    "blood_urea": 58,
    "serum_creatinine": 2.0,
    "sodium": 136,
    "potassium": 5.0,
    "hemoglobin": 11.2,
    "hypertension": 1,
    "urine_albumin": 2,
    "total_bilirubin": 2.3,
    "direct_bilirubin": 1.0,
    "alkaline_phosphatase": 210,
    "sgpt": 84,
    "sgot": 82,
    "total_proteins": 6.4,
    "albumin": 3.3,
}


@pytest.fixture()
def phase11_client(tmp_path: Path) -> Generator[tuple[TestClient, sessionmaker], None, None]:
    """Provide isolated SQLite DB and FastAPI TestClient."""
    db_file = tmp_path / "test_phase11.db"
    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def _override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    auth_rate_limiter.reset()
    api_rate_limiter.reset()
    try:
        with TestClient(app) as client:
            yield client, TestingSessionLocal
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_model_reference_endpoint_and_security_headers(
    phase11_client: tuple[TestClient, sessionmaker],
) -> None:
    """Verify GET /reference/models returns 4-disease metrics and security headers."""
    client, _ = phase11_client
    resp = client.get("/api/v1/reference/models")
    assert resp.status_code == 200
    assert resp.headers["x-content-type-options"] == "nosniff"
    assert resp.headers["x-frame-options"] == "DENY"
    assert resp.headers["referrer-policy"] == "strict-origin-when-cross-origin"

    payload = resp.json()
    assert payload["disclaimer"] == "This is a screening aid, not a diagnosis."
    assert len(payload["models"]) == 4
    diseases = {m["disease"]: m for m in payload["models"]}
    assert set(diseases.keys()) == {"diabetes", "heart", "kidney", "liver"}
    assert diseases["diabetes"]["metrics"]["best_test"]["roc_auc"] > 0.75


def test_ocr_magic_bytes_rejects_spoofed_pdf_or_png(
    phase11_client: tuple[TestClient, sessionmaker],
) -> None:
    """Reject spoofed MIME types where file header does not match PDF/PNG/JPG."""
    client, _ = phase11_client
    reg = client.post(
        "/api/v1/auth/register",
        json={"name": "Sec User", "email": "sec@example.com", "password": "Password123!"},
    )
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    spoof_pdf = client.post(
        "/api/v1/ocr/extract",
        headers=headers,
        files={"file": ("spoof.pdf", b"MZ-NOT-A-REAL-PDF", "application/pdf")},
    )
    assert spoof_pdf.status_code == 400
    assert "signature" in spoof_pdf.json()["detail"].lower()

    spoof_png = client.post(
        "/api/v1/ocr/extract",
        headers=headers,
        files={"file": ("spoof.png", b"<html>not-a-png</html>", "image/png")},
    )
    assert spoof_png.status_code == 400


def test_admin_weekly_stats_and_user_account_deletion(
    phase11_client: tuple[TestClient, sessionmaker],
) -> None:
    """Verify admin weekly/high-risk analytics and full DELETE /users/me data removal."""
    client, session_factory = phase11_client

    with session_factory() as db:
        db.add(
            User(
                name="Admin One",
                email="admin11@example.com",
                hashed_password=hash_password("AdminPass123!"),
                role="admin",
            )
        )
        db.commit()

    # Register patient and create an assessment + demo appointment
    reg = client.post(
        "/api/v1/auth/register",
        json={"name": "Erase Me", "email": "erase@example.com", "password": "Password123!"},
    )
    user_headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    pred = client.post(
        "/api/v1/assessments/predict",
        headers=user_headers,
        json={"source": "manual", "verified_values": SAMPLE_VALID_VALUES},
    )
    assert pred.status_code == 201

    appt = client.post(
        "/api/v1/appointments",
        headers=user_headers,
        json={
            "doctor_name": "Dr. Demo",
            "specialty": "Cardiology",
            "hospital": "Demo Heart Care",
            "datetime": "2026-12-20T10:00:00Z",
        },
    )
    assert appt.status_code == 201

    # Admin inspects stats
    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin11@example.com", "password": "AdminPass123!"},
    )
    admin_headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}

    stats = client.get("/api/v1/admin/stats", headers=admin_headers)
    assert stats.status_code == 200
    stats_body = stats.json()
    assert stats_body["assessment_count"] == 1
    assert stats_body["high_risk_count"] >= 1
    assert len(stats_body["assessments_per_week"]) == 1
    assert stats_body["assessments_per_week"][0]["count"] == 1

    # User permanently deletes account and all associated data
    del_resp = client.delete("/api/v1/users/me", headers=user_headers)
    assert del_resp.status_code == 200
    assert del_resp.json()["deleted"] is True

    # Token is no longer valid and all assessments were cascaded
    me_after = client.get("/api/v1/auth/me", headers=user_headers)
    assert me_after.status_code == 401

    stats_after = client.get("/api/v1/admin/stats", headers=admin_headers)
    assert stats_after.status_code == 200
    assert stats_after.json()["assessment_count"] == 0
