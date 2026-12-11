"""OpenStreetMap Nominatim + Overpass hospital finder service (no paid API key)."""

from __future__ import annotations

import asyncio
import math
import time
from typing import Any

import httpx

USER_AGENT = "MedRisk-AI/0.1 (Academic Preventive Screening Project; contact=medrisk-demo@example.com)"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
DISCLAIMER_NOTE = (
    "Hospital data is from OpenStreetMap and may be incomplete. Please confirm by phone."
)

# Simple in-memory TTL caches to respect OpenStreetMap usage policies
_GEO_CACHE: dict[str, tuple[float, tuple[float, float, str]]] = {}
_HOSPITAL_CACHE: dict[tuple[float, float, int, str], tuple[float, list[dict[str, Any]]]] = {}
_LAST_NOMINATIM_TS = 0.0
_NOMINATIM_LOCK = asyncio.Lock()

GEO_TTL_SECONDS = 86400
HOSPITAL_TTL_SECONDS = 600

SPECIALTY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "diabetes": ("diabet", "endocrin", "metabolic", "internal"),
    "diabetologist": ("diabet", "endocrin", "metabolic", "internal"),
    "endocrinologist": ("diabet", "endocrin", "metabolic"),
    "heart": ("cardio", "heart", "vascular"),
    "cardiologist": ("cardio", "heart", "vascular"),
    "kidney": ("nephro", "kidney", "renal", "dialysis", "urology"),
    "nephrologist": ("nephro", "kidney", "renal", "dialysis"),
    "liver": ("hepato", "gastro", "liver", "digestive"),
    "hepatologist": ("hepato", "gastro", "liver", "digestive"),
    "gastroenterologist": ("hepato", "gastro", "liver", "digestive"),
}


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Calculate distance in kilometers between two WGS84 coordinates."""
    r = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


async def geocode_city(city: str) -> tuple[float, float, str]:
    """Geocode a city or area string via OpenStreetMap Nominatim with caching & rate limit."""
    global _LAST_NOMINATIM_TS
    key = city.strip().lower()
    now = time.monotonic()

    cached = _GEO_CACHE.get(key)
    if cached and now - cached[0] < GEO_TTL_SECONDS:
        return cached[1]

    async with _NOMINATIM_LOCK:
        # Respect Nominatim 1 request/second policy
        elapsed = time.monotonic() - _LAST_NOMINATIM_TS
        if elapsed < 1.05:
            await asyncio.sleep(1.05 - elapsed)
        _LAST_NOMINATIM_TS = time.monotonic()

        async with httpx.AsyncClient(
            timeout=10.0, headers={"User-Agent": USER_AGENT}
        ) as client:
            resp = await client.get(
                NOMINATIM_URL,
                params={"q": city, "format": "json", "limit": 1},
            )
            resp.raise_for_status()
            items = resp.json()

    if not items:
        raise ValueError(f"Could not find location '{city}' on OpenStreetMap.")

    first = items[0]
    result = (float(first["lat"]), float(first["lon"]), str(first.get("display_name", city)))
    _GEO_CACHE[key] = (time.monotonic(), result)
    return result


def _matches_specialty(tags: dict[str, str], name: str, specialty: str) -> bool:
    spec_lower = specialty.strip().lower()
    if not spec_lower or spec_lower in {"all", "general", "general physician"}:
        return False

    keywords: tuple[str, ...] = ()
    for k, kws in SPECIALTY_KEYWORDS.items():
        if k in spec_lower:
            keywords = kws
            break
    if not keywords:
        keywords = (spec_lower,)

    haystack = " ".join(
        [
            tags.get("healthcare:speciality", ""),
            tags.get("healthcare", ""),
            tags.get("description", ""),
            name,
        ]
    ).lower()
    return any(kw in haystack for kw in keywords)


def _format_address(tags: dict[str, str]) -> str:
    parts = [
        tags.get("addr:housenumber", ""),
        tags.get("addr:street", ""),
        tags.get("addr:suburb", ""),
        tags.get("addr:city", "") or tags.get("addr:town", ""),
        tags.get("addr:postcode", ""),
    ]
    joined = ", ".join(p.strip() for p in parts if p and p.strip())
    return joined or tags.get("addr:full", "Address not listed on OpenStreetMap")


def _parse_overpass_elements(
    elements: list[dict[str, Any]],
    origin_lat: float,
    origin_lng: float,
    specialty: str,
) -> list[dict[str, Any]]:
    seen_names: set[str] = set()
    facilities: list[dict[str, Any]] = []

    for elem in elements:
        tags: dict[str, str] = elem.get("tags") or {}
        name = tags.get("name")
        if not name:
            continue

        lat = elem.get("lat") or (elem.get("center") or {}).get("lat")
        lng = elem.get("lon") or (elem.get("center") or {}).get("lon")
        if lat is None or lng is None:
            continue

        dedupe_key = f"{name.lower()}:{round(float(lat), 3)}:{round(float(lng), 3)}"
        if dedupe_key in seen_names:
            continue
        seen_names.add(dedupe_key)

        lat_f = float(lat)
        lng_f = float(lng)
        dist = haversine_km(origin_lat, origin_lng, lat_f, lng_f)
        spec_match = _matches_specialty(tags, name, specialty)

        facilities.append(
            {
                "id": f"osm-{elem.get('type', 'n')}-{elem.get('id')}",
                "name": name,
                "amenity": tags.get("amenity", "hospital"),
                "specialty_tag": tags.get("healthcare:speciality"),
                "specialty_match": spec_match,
                "address": _format_address(tags),
                "phone": tags.get("phone") or tags.get("contact:phone"),
                "lat": lat_f,
                "lng": lng_f,
                "distance_km": dist,
                "osm_directions_url": f"https://www.openstreetmap.org/directions?from={origin_lat}%2C{origin_lng}&to={lat_f}%2C{lng_f}",
                "google_maps_url": f"https://www.google.com/maps/dir/?api=1&destination={lat_f},{lng_f}",
            }
        )

    # Prioritize specialty matches first, then nearest distance
    facilities.sort(key=lambda f: (0 if f["specialty_match"] else 1, f["distance_km"]))
    return facilities[:30]


async def find_nearby_hospitals(
    *,
    lat: float | None = None,
    lng: float | None = None,
    city: str | None = None,
    radius: int = 5000,
    specialty: str = "",
) -> dict[str, Any]:
    """Query OpenStreetMap Nominatim & Overpass for nearby hospitals/clinics."""
    resolved_label = city or "Your location"
    if (lat is None or lng is None) and city:
        try:
            lat, lng, resolved_label = await geocode_city(city)
        except Exception as exc:
            return {
                "center": None,
                "resolved_location": city,
                "radius_m": radius,
                "specialty": specialty,
                "count": 0,
                "hospitals": [],
                "fallback_used": True,
                "notice": f"Could not look up '{city}' right now ({exc}). Try entering another city or using browser GPS.",
                "disclaimer": DISCLAIMER_NOTE,
            }

    if lat is None or lng is None:
        raise ValueError("Provide either lat & lng coordinates or a city name.")

    radius = max(500, min(radius, 25000))
    cache_key = (round(lat, 3), round(lng, 3), radius, specialty.strip().lower())
    now = time.monotonic()

    cached = _HOSPITAL_CACHE.get(cache_key)
    if cached and now - cached[0] < HOSPITAL_TTL_SECONDS:
        hospitals = cached[1]
        return {
            "center": {"lat": lat, "lng": lng},
            "resolved_location": resolved_label,
            "radius_m": radius,
            "specialty": specialty,
            "count": len(hospitals),
            "hospitals": hospitals,
            "fallback_used": False,
            "notice": None,
            "disclaimer": DISCLAIMER_NOTE,
        }

    overpass_ql = f"""
    [out:json][timeout:12];
    (
      node["amenity"~"hospital|clinic|doctors"](around:{radius},{lat},{lng});
      way["amenity"~"hospital|clinic|doctors"](around:{radius},{lat},{lng});
    );
    out center 60;
    """

    try:
        async with httpx.AsyncClient(
            timeout=14.0, headers={"User-Agent": USER_AGENT}
        ) as client:
            resp = await client.post(OVERPASS_URL, data={"data": overpass_ql})
            resp.raise_for_status()
            data = resp.json()

        hospitals = _parse_overpass_elements(
            data.get("elements", []), lat, lng, specialty
        )
        _HOSPITAL_CACHE[cache_key] = (time.monotonic(), hospitals)
        return {
            "center": {"lat": lat, "lng": lng},
            "resolved_location": resolved_label,
            "radius_m": radius,
            "specialty": specialty,
            "count": len(hospitals),
            "hospitals": hospitals,
            "fallback_used": False,
            "notice": None,
            "disclaimer": DISCLAIMER_NOTE,
        }
    except Exception:
        return {
            "center": {"lat": lat, "lng": lng},
            "resolved_location": resolved_label,
            "radius_m": radius,
            "specialty": specialty,
            "count": 0,
            "hospitals": [],
            "fallback_used": True,
            "notice": "OpenStreetMap Overpass API is temporarily busy or offline. Please retry in a moment or search directly on OpenStreetMap/Google Maps.",
            "disclaimer": DISCLAIMER_NOTE,
        }
