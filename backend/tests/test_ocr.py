"""Tests for OCR extraction, OpenCV preprocessing, unit conversion, and reference tooltips."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.database import Base, get_db
from app.core.rate_limit import api_rate_limiter, auth_rate_limiter
from app.main import app
from app.services.ocr_service import extract_lab_report

ROOT_DIR = Path(__file__).resolve().parents[2]
SAMPLE_DIR = ROOT_DIR / "sample_reports"


@pytest.fixture()
def ocr_client(tmp_path: Path) -> Generator[TestClient, None, None]:
    """Provide an isolated FastAPI TestClient for OCR and reference endpoints."""
    db_file = tmp_path / "test_ocr.db"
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


def _auth_headers(client: TestClient) -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "name": "OCR Tester",
            "email": "ocr@example.com",
            "password": "StrongPassword123",
        },
    )
    assert resp.status_code == 201
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_reference_labs_endpoint_has_english_and_tamil_tooltips(
    ocr_client: TestClient,
) -> None:
    """Verify GET /api/v1/reference/labs returns bilingual descriptions and normal ranges."""
    resp = ocr_client.get("/api/v1/reference/labs")
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["disclaimer"] == "This is a screening aid, not a diagnosis."

    labs = payload["labs"]
    for required_key in ("glucose", "serum_creatinine", "hemoglobin", "sgpt", "total_bilirubin"):
        assert required_key in labs
        assert labs[required_key]["description_en"]
        assert labs[required_key]["description_ta"]
        assert labs[required_key]["synonyms"]


def test_ocr_upload_validation_and_auth(ocr_client: TestClient) -> None:
    """Verify /ocr/extract requires auth and validates file type, empty, and size."""
    sample_pdf = SAMPLE_DIR / "sample_1_table_report.pdf"
    with sample_pdf.open("rb") as f:
        unauth = ocr_client.post(
            "/api/v1/ocr/extract",
            files={"file": ("sample_1_table_report.pdf", f, "application/pdf")},
        )
    assert unauth.status_code == 401

    headers = _auth_headers(ocr_client)

    # Unsupported extension
    bad_ext = ocr_client.post(
        "/api/v1/ocr/extract",
        headers=headers,
        files={"file": ("notes.txt", b"glucose 120", "text/plain")},
    )
    assert bad_ext.status_code == 400

    # Empty file
    empty_file = ocr_client.post(
        "/api/v1/ocr/extract",
        headers=headers,
        files={"file": ("empty.pdf", b"", "application/pdf")},
    )
    assert empty_file.status_code == 400

    # Oversized (> 10 MB)
    too_big = ocr_client.post(
        "/api/v1/ocr/extract",
        headers=headers,
        files={"file": ("huge.pdf", b"x" * (10 * 1024 * 1024 + 10), "application/pdf")},
    )
    assert too_big.status_code == 413


def test_ocr_extract_endpoint_with_table_and_unit_conversion(
    ocr_client: TestClient,
) -> None:
    """Verify POST /api/v1/ocr/extract parses table PDF and SI unit conversions."""
    headers = _auth_headers(ocr_client)

    # Sample 2 includes glucose in mmol/L (6.5 -> ~117.12 mg/dL) and creatinine in umol/L (97 -> ~1.10 mg/dL)
    sample2 = SAMPLE_DIR / "sample_2_plain_list.pdf"
    with sample2.open("rb") as f:
        resp = ocr_client.post(
            "/api/v1/ocr/extract",
            headers=headers,
            files={"file": ("sample_2_plain_list.pdf", f, "application/pdf")},
        )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["extraction_method"] == "pdfplumber_text"
    assert data["extracted_values"]["glucose"] == pytest.approx(117.12, abs=0.5)
    assert data["extracted_values"]["serum_creatinine"] == pytest.approx(1.10, abs=0.05)
    assert "age" in data["all_missing_required_features"]
    assert "diabetes" in data["missing_required_by_disease"]


@pytest.mark.parametrize(
    "filename",
    [
        "sample_1_table_report.pdf",
        "sample_2_plain_list.pdf",
        "sample_3_scanned_pdf.pdf",
        "sample_4_rotated_scan.png",
        "sample_5_low_quality.jpg",
    ],
)
def test_ocr_accuracy_on_all_five_synthetic_reports(filename: str) -> None:
    """Verify high extraction accuracy across all 5 synthetic report layouts."""
    truth = json.loads((SAMPLE_DIR / "ground_truth.json").read_text(encoding="utf-8"))[filename]
    result = extract_lab_report(SAMPLE_DIR / filename)
    extracted = result["extracted_values"]

    matched = 0
    for key, exp_val in truth.items():
        if key in extracted:
            tol = max(0.3, abs(exp_val) * 0.03)
            if abs(extracted[key] - exp_val) <= tol:
                matched += 1

    accuracy = matched / len(truth)
    assert accuracy >= 0.85, f"{filename} accuracy too low: {matched}/{len(truth)} ({extracted})"
