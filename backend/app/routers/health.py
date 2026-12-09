"""Health check endpoint router."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core.config import Settings, get_settings

router = APIRouter(tags=["Health"])


class HealthResponse(BaseModel):
    """Response payload for service health checks."""

    status: str
    app: str
    environment: str
    version: str
    disclaimer: str


@router.get("/health", response_model=HealthResponse, summary="Health check")
def health_check(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """Return service status, metadata, and the mandatory screening disclaimer."""
    return HealthResponse(
        status="ok",
        app=settings.APP_NAME,
        environment=settings.APP_ENV,
        version=settings.APP_VERSION,
        disclaimer=settings.DISCLAIMER,
    )
