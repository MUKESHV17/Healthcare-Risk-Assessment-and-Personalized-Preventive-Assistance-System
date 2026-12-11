"""End-to-end API tests for auth, validation, predict, whatif, history isolation, compare, trends, and admin."""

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

SAMPLE_FULL_BIOMARKERS = {
    "age": 50,
    "sex": "Male",
    "glucose": 158,
    "bmi": 30.2,
    "blood_pressure": 86,
    "resting_bp": 146,
    "cholesterol": 244,
    "chest_pain_type": 2,
    "exercise_angina": 1,
    "max_heart_rate": 138,
    "blood_urea": 52,
    "serum_creatinine": 1.8,
    "sodium": 136,
    "potassium": 4.9,
    "hemoglobin": 11.8,
    "hypertension": 1,
    "urine_albumin": 1,
    "total_bilirubin": 2.1,
    "direct_bilirubin": 0.9,
    "alkaline_phosphatase": 195,
    "sgpt": 72,
    "sgot": 76,
    "total_proteins": 6.5,
    "albumin": 3.4,
}


@pytest.fixture()
def test_db_session(tmp_path: Path) -> Generator[sessionmaker, None, None]:
    """Provide an isolated SQLite database per test module run."""
    db_file = tmp_path / "test_api.db"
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
        yield TestingSessionLocal
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client(test_db_session: sessionmaker) -> TestClient:
    """Return FastAPI TestClient wired to the isolated test DB."""
    return TestClient(app)


def _register_and_header(
    client: TestClient,
    email: str,
    name: str = "Test Patient",
    password: str = "StrongPass123",
) -> tuple[dict[str, str], dict]:
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "name": name,
            "email": email,
            "password": password,
            "age": 44,
            "gender": "Male",
            "height_cm": 172,
            "weight_kg": 78,
            "language": "en",
        },
    )
    assert resp.status_code == 201, resp.text
    payload = resp.json()
    headers = {"Authorization": f"Bearer {payload['access_token']}"}
    return headers, payload


def test_auth_register_login_me_and_profile_update(client: TestClient) -> None:
    """Verify registration, duplicate check, login, /auth/me, and PUT /users/me."""
    headers, reg = _register_and_header(client, "patient1@example.com", name="Priya")
    assert reg["user"]["role"] == "patient"
    assert "hashed_password" not in reg["user"]

    # Duplicate email returns 409
    dup = client.post(
        "/api/v1/auth/register",
        json={"name": "Priya", "email": "patient1@example.com", "password": "StrongPass123"},
    )
    assert dup.status_code == 409

    # Wrong password returns 401
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "patient1@example.com", "password": "WrongPassword"},
    )
    assert bad_login.status_code == 401

    # Valid login returns token
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "patient1@example.com", "password": "StrongPass123"},
    )
    assert login_resp.status_code == 200
    assert login_resp.json()["token_type"] == "bearer"

    # /auth/me without token fails
    assert client.get("/api/v1/auth/me").status_code == 401

    # /auth/me with token succeeds
    me_resp = client.get("/api/v1/auth/me", headers=headers)
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "patient1@example.com"

    # PUT /users/me updates language and weight
    upd = client.put(
        "/api/v1/users/me",
        headers=headers,
        json={"language": "ta", "weight_kg": 72.5},
    )
    assert upd.status_code == 200
    assert upd.json()["language"] == "ta"
    assert upd.json()["weight_kg"] == 72.5


def test_predict_validation_errors(client: TestClient) -> None:
    """Verify Pydantic rejects impossible lab values and cross-field inconsistencies."""
    headers, _ = _register_and_header(client, "val@example.com")

    # Out-of-range glucose
    bad_range = client.post(
        "/api/v1/assessments/predict",
        headers=headers,
        json={
            "verified_values": {"glucose": 2500, "bmi": 24, "blood_pressure": 80, "age": 40}
        },
    )
    assert bad_range.status_code == 422
    assert bad_range.json()["error"]["code"] == "VALIDATION_ERROR"

    # Direct bilirubin > Total bilirubin
    bad_cross = client.post(
        "/api/v1/assessments/predict",
        headers=headers,
        json={
            "verified_values": {
                "age": 40,
                "sex": "Male",
                "total_bilirubin": 1.0,
                "direct_bilirubin": 2.5,
                "alkaline_phosphatase": 90,
                "sgpt": 30,
                "sgot": 28,
                "total_proteins": 7.0,
                "albumin": 4.0,
            }
        },
    )
    assert bad_cross.status_code == 422


def test_predict_whatif_and_user_history_isolation(client: TestClient) -> None:
    """Verify predict saves assessment, whatif does NOT save, and users are isolated."""
    headers_a, _ = _register_and_header(client, "usera@example.com", name="User A")
    headers_b, _ = _register_and_header(client, "userb@example.com", name="User B")

    pred_resp = client.post(
        "/api/v1/assessments/predict",
        headers=headers_a,
        json={
            "source": "manual",
            "verified_values": SAMPLE_FULL_BIOMARKERS,
            "lifestyle": {
                "smoking": "never",
                "activity": "light",
                "diet_type": "veg",
                "family_history": ["diabetes"],
            },
        },
    )
    assert pred_resp.status_code == 201, pred_resp.text
    assessment = pred_resp.json()
    assessment_id = assessment["id"]
    assert assessment["results"]["predicted_count"] == 4
    assert "diet_advice" in assessment["plan"]
    assert assessment["disclaimer"] == "This is a screening aid, not a diagnosis."

    # What-if improves glucose & BMI without saving a new assessment
    whatif_resp = client.post(
        "/api/v1/assessments/whatif",
        headers=headers_a,
        json={
            "assessment_id": assessment_id,
            "modified_values": {"glucose": 92, "bmi": 22.8},
        },
    )
    assert whatif_resp.status_code == 200, whatif_resp.text
    whatif_data = whatif_resp.json()
    assert whatif_data["saved"] is False
    assert (
        whatif_data["diseases"]["diabetes"]["new_probability"]
        < whatif_data["diseases"]["diabetes"]["baseline_probability"]
    )
    assert whatif_data["diseases"]["diabetes"]["status"] == "improved"

    # History for User A still has only 1 assessment (whatif was NOT saved)
    hist_a = client.get("/api/v1/assessments", headers=headers_a)
    assert hist_a.status_code == 200
    assert len(hist_a.json()) == 1

    # User B cannot see User A's history, detail, whatif, or delete it
    hist_b = client.get("/api/v1/assessments", headers=headers_b)
    assert hist_b.status_code == 200
    assert hist_b.json() == []

    assert client.get(f"/api/v1/assessments/{assessment_id}", headers=headers_b).status_code == 404
    assert (
        client.post(
            "/api/v1/assessments/whatif",
            headers=headers_b,
            json={"assessment_id": assessment_id, "modified_values": {"glucose": 95}},
        ).status_code
        == 404
    )
    assert client.delete(f"/api/v1/assessments/{assessment_id}", headers=headers_b).status_code == 404


def test_compare_trends_and_delete(client: TestClient) -> None:
    """Verify compare?a=ID&b=ID, /trends, and DELETE /assessments/{id}."""
    headers, _ = _register_and_header(client, "trends@example.com")

    # Baseline (worse) assessment
    r1 = client.post(
        "/api/v1/assessments/predict",
        headers=headers,
        json={"verified_values": SAMPLE_FULL_BIOMARKERS},
    )
    assert r1.status_code == 201
    id_a = r1.json()["id"]

    # Follow-up (improved) assessment
    improved_markers = dict(SAMPLE_FULL_BIOMARKERS)
    improved_markers.update(
        {
            "glucose": 96,
            "bmi": 24.0,
            "cholesterol": 175,
            "resting_bp": 116,
            "exercise_angina": 0,
            "chest_pain_type": 3,
            "serum_creatinine": 0.9,
            "blood_urea": 24,
            "hemoglobin": 14.5,
            "hypertension": 0,
            "total_bilirubin": 0.7,
            "direct_bilirubin": 0.2,
            "sgpt": 26,
            "sgot": 24,
        }
    )
    r2 = client.post(
        "/api/v1/assessments/predict",
        headers=headers,
        json={"verified_values": improved_markers},
    )
    assert r2.status_code == 201
    id_b = r2.json()["id"]

    # Compare a -> b
    cmp_resp = client.get(
        f"/api/v1/assessments/compare?a={id_a}&b={id_b}", headers=headers
    )
    assert cmp_resp.status_code == 200, cmp_resp.text
    cmp_data = cmp_resp.json()
    assert cmp_data["disease_changes"]["diabetes"]["status"] == "improved"
    assert cmp_data["disease_changes"]["kidney"]["status"] == "improved"
    assert cmp_data["lab_changes"]["glucose"]["direction"] == "decreased"
    assert cmp_data["lab_changes"]["glucose"]["delta"] == pytest.approx(-62.0)

    # Trends
    trends_resp = client.get("/api/v1/trends", headers=headers)
    assert trends_resp.status_code == 200
    trends_data = trends_resp.json()
    assert trends_data["assessments_count"] == 2
    assert len(trends_data["risk_series"]["diabetes"]) == 2
    assert len(trends_data["lab_series"]["glucose"]) == 2
    assert trends_data["overall_summary"]["diabetes"]["status"] == "improved"

    # Delete assessment a
    del_resp = client.delete(f"/api/v1/assessments/{id_a}", headers=headers)
    assert del_resp.status_code == 200
    assert del_resp.json()["deleted"] is True
    assert client.get(f"/api/v1/assessments/{id_a}", headers=headers).status_code == 404


def test_admin_rbac_stats_and_users(
    client: TestClient, test_db_session: sessionmaker
) -> None:
    """Verify patients get 403 on admin routes while admins can inspect stats and users."""
    patient_headers, _ = _register_and_header(client, "normal@example.com")
    client.post(
        "/api/v1/assessments/predict",
        headers=patient_headers,
        json={"verified_values": SAMPLE_FULL_BIOMARKERS},
    )

    # Patient blocked with 403
    assert client.get("/api/v1/admin/stats", headers=patient_headers).status_code == 403
    assert client.get("/api/v1/admin/users", headers=patient_headers).status_code == 403

    # Create admin directly in DB and log in
    db = test_db_session()
    try:
        admin = User(
            name="Admin",
            email="admin@example.com",
            hashed_password=hash_password("AdminPass123"),
            role="admin",
            language="en",
        )
        db.add(admin)
        db.commit()
    finally:
        db.close()

    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "AdminPass123"},
    )
    assert admin_login.status_code == 200
    admin_headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}

    stats_resp = client.get("/api/v1/admin/stats", headers=admin_headers)
    assert stats_resp.status_code == 200
    stats = stats_resp.json()
    assert stats["user_count"] == 2
    assert stats["patient_count"] == 1
    assert stats["admin_count"] == 1
    assert stats["assessment_count"] == 1

    users_resp = client.get("/api/v1/admin/users", headers=admin_headers)
    assert users_resp.status_code == 200
    assert len(users_resp.json()) == 2
