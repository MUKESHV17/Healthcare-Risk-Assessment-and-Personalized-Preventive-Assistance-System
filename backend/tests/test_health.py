"""Smoke tests for the MedRisk AI backend."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint_returns_ok_and_disclaimer() -> None:
    """Verify GET /health returns status ok and the required screening disclaimer."""
    response = client.get("/health")
    assert response.status_code == 200

    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["app"] == "MedRisk AI"
    assert payload["disclaimer"] == "This is a screening aid, not a diagnosis."
