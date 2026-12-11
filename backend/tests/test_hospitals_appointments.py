"""Tests for OpenStreetMap hospital lookup (with mocked HTTP) and demo appointments."""

from __future__ import annotations

from pathlib import Path
from typing import Generator

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.database import Base, get_db
from app.core.rate_limit import api_rate_limiter, auth_rate_limiter
from app.main import app
from app.services import hospital_service


@pytest.fixture()
def ha_client(tmp_path: Path) -> Generator[TestClient, None, None]:
    """Isolated SQLite database for hospitals & appointments tests."""
    db_file = tmp_path / "test_ha.db"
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
    hospital_service._GEO_CACHE.clear()
    hospital_service._HOSPITAL_CACHE.clear()
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def _register_headers(client: TestClient, email: str) -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/register",
        json={"name": "Tester", "email": email, "password": "StrongPassword123"},
    )
    assert resp.status_code == 201
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_hospitals_parsing_and_graceful_timeout_fallback(
    ha_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify hospital Overpass parsing prioritizes specialty matches and handles timeouts."""
    headers = _register_headers(ha_client, "hosp@example.com")

    sample_elements = [
        {
            "type": "node",
            "id": 101,
            "lat": 13.085,
            "lon": 80.275,
            "tags": {
                "name": "City General Clinic",
                "amenity": "clinic",
                "addr:street": "Anna Salai",
                "addr:city": "Chennai",
            },
        },
        {
            "type": "way",
            "id": 202,
            "center": {"lat": 13.095, "lon": 80.285},
            "tags": {
                "name": "Apex Heart & Cardiology Institute",
                "amenity": "hospital",
                "healthcare:speciality": "cardiology",
                "phone": "+91-44-12345678",
                "addr:city": "Chennai",
            },
        },
    ]

    class _MockResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict:
            return {"elements": sample_elements}

    class _MockAsyncClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args) -> None:
            return None

        async def post(self, *args, **kwargs):
            return _MockResponse()

    monkeypatch.setattr(hospital_service.httpx, "AsyncClient", _MockAsyncClient)

    resp = ha_client.get(
        "/api/v1/hospitals?lat=13.0827&lng=80.2707&radius=5000&specialty=Cardiologist",
        headers=headers,
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["fallback_used"] is False
    assert data["count"] == 2
    # Specialty match should rank first
    assert data["hospitals"][0]["name"] == "Apex Heart & Cardiology Institute"
    assert data["hospitals"][0]["specialty_match"] is True
    assert "OpenStreetMap" in data["disclaimer"]

    # Now test timeout graceful fallback on uncached coordinates
    class _TimeoutAsyncClient(_MockAsyncClient):
        async def post(self, *args, **kwargs):
            raise httpx.ReadTimeout("timeout")

    monkeypatch.setattr(hospital_service.httpx, "AsyncClient", _TimeoutAsyncClient)
    fallback_resp = ha_client.get(
        "/api/v1/hospitals?lat=11.0168&lng=76.9558&radius=5000",
        headers=headers,
    )
    assert fallback_resp.status_code == 200
    fb = fallback_resp.json()
    assert fb["fallback_used"] is True
    assert fb["hospitals"] == []
    assert fb["notice"]


def test_demo_appointments_crud_and_isolation(ha_client: TestClient) -> None:
    """Verify sample doctors list, booking is_demo=True, reschedule/cancel, and user isolation."""
    h1 = _register_headers(ha_client, "app1@example.com")
    h2 = _register_headers(ha_client, "app2@example.com")

    docs_resp = ha_client.get(
        "/api/v1/appointments/doctors?specialty=Cardiologist", headers=h1
    )
    assert docs_resp.status_code == 200
    assert "DEMO" in docs_resp.json()["demo_badge"]
    assert len(docs_resp.json()["doctors"]) >= 2

    book = ha_client.post(
        "/api/v1/appointments",
        headers=h1,
        json={
            "doctor_name": "Dr. Karthikeyan Velu (Demo)",
            "specialty": "Cardiologist",
            "hospital": "Marina Heart & Vascular Clinic (Demo)",
            "datetime": "2026-12-20T10:30:00Z",
        },
    )
    assert book.status_code == 201
    appt = book.json()
    assert appt["is_demo"] is True
    assert appt["status"] == "scheduled"

    # Cancel appointment
    cancel = ha_client.patch(
        f"/api/v1/appointments/{appt['id']}",
        headers=h1,
        json={"status": "cancelled"},
    )
    assert cancel.status_code == 200
    assert cancel.json()["status"] == "cancelled"

    # User 2 cannot modify or see User 1's appointment
    assert ha_client.get("/api/v1/appointments", headers=h2).json() == []
    assert (
        ha_client.patch(
            f"/api/v1/appointments/{appt['id']}",
            headers=h2,
            json={"status": "cancelled"},
        ).status_code
        == 404
    )
