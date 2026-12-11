"""End-to-end integration test simulating the Phase 7 frontend flow with sample reports."""

from __future__ import annotations

from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.database import Base, get_db
from app.core.rate_limit import api_rate_limiter, auth_rate_limiter
from app.main import app

ROOT_DIR = Path(__file__).resolve().parents[2]
SAMPLE_DIR = ROOT_DIR / "sample_reports"


@pytest.fixture()
def e2e_client(tmp_path: Path) -> Generator[TestClient, None, None]:
    """Isolated SQLite database for full OCR -> Predict -> Results -> What-If flow."""
    db_file = tmp_path / "test_e2e.db"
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
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.mark.parametrize(
    ("filename", "content_type"),
    [
        ("sample_1_table_report.pdf", "application/pdf"),
        ("sample_4_rotated_scan.png", "image/png"),
    ],
)
def test_full_phase7_ocr_to_results_and_whatif_flow(
    e2e_client: TestClient, filename: str, content_type: str
) -> None:
    """Exercise OCR upload -> verify/merge Step 3 -> predict -> results -> what-if -> trends."""
    reg = e2e_client.post(
        "/api/v1/auth/register",
        json={
            "name": "Phase 7 Tester",
            "email": f"p7_{filename}@example.com",
            "password": "StrongPassword123",
            "age": 52,
            "gender": "Male",
            "height_cm": 172,
            "weight_kg": 84,
            "language": "en",
        },
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    # Step 1 & 2: OCR extraction
    sample_path = SAMPLE_DIR / filename
    with sample_path.open("rb") as f:
        ocr_resp = e2e_client.post(
            "/api/v1/ocr/extract",
            headers=headers,
            files={"file": (filename, f, content_type)},
        )
    assert ocr_resp.status_code == 200, ocr_resp.text
    extracted = ocr_resp.json()["extracted_values"]
    assert len(extracted) >= 18

    # Step 3 & 4: Merge About You + Lifestyle and submit predict
    verified = {
        **extracted,
        "age": 52,
        "sex": 1,
        "bmi": 28.4,
        "hypertension": 1,
        "chest_pain_type": 2,
        "exercise_angina": 0,
    }
    pred_resp = e2e_client.post(
        "/api/v1/assessments/predict",
        headers=headers,
        json={
            "source": "ocr",
            "raw_values": extracted,
            "verified_values": verified,
            "lifestyle": {
                "smoking": "never",
                "activity": "light",
                "diet_type": "veg",
                "alcohol": "none",
                "family_history": ["diabetes"],
            },
            "report_filename": filename,
        },
    )
    assert pred_resp.status_code == 201, pred_resp.text
    created = pred_resp.json()
    assert created["results"]["predicted_count"] == 4
    assert created["plan"]["summary"]["en"]
    assert len(created["plan"]["retest_schedule"]) == 4

    # Results retrieval
    get_resp = e2e_client.get(f"/api/v1/assessments/{created['id']}", headers=headers)
    assert get_resp.status_code == 200

    # What-If simulation
    whatif_resp = e2e_client.post(
        "/api/v1/assessments/whatif",
        headers=headers,
        json={
            "assessment_id": created["id"],
            "modified_values": {"glucose": 88, "bmi": 22.5, "cholesterol": 170},
        },
    )
    assert whatif_resp.status_code == 200
    assert whatif_resp.json()["saved"] is False

    # Dashboard trends endpoint
    trends_resp = e2e_client.get("/api/v1/trends", headers=headers)
    assert trends_resp.status_code == 200
    assert trends_resp.json()["assessments_count"] == 1
