"""Nearby hospitals endpoint backed by OpenStreetMap Nominatim + Overpass."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.rate_limit import api_rate_limiter
from app.core.security import get_current_user
from app.models.user import User
from app.services.hospital_service import find_nearby_hospitals

router = APIRouter(
    prefix="/hospitals",
    tags=["Hospitals"],
    dependencies=[Depends(api_rate_limiter)],
)


@router.get("", summary="Find nearby hospitals and clinics via OpenStreetMap")
async def search_hospitals(
    lat: float | None = Query(default=None, ge=-90, le=90),
    lng: float | None = Query(default=None, ge=-180, le=180),
    city: str | None = Query(default=None, min_length=2, max_length=120),
    radius: int = Query(default=5000, ge=500, le=25000),
    specialty: str = Query(default="", max_length=100),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """Search nearby hospitals/clinics by GPS coordinates or city name."""
    _ = current_user
    if (lat is None or lng is None) and not city:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Provide either lat & lng coordinates or a city name.",
        )

    return await find_nearby_hospitals(
        lat=lat,
        lng=lng,
        city=city,
        radius=radius,
        specialty=specialty,
    )
