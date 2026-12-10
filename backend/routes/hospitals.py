"""
Smart Hospital Finder Routes Module
Extends /api/hospitals/search with multi-filter search, emergency filter,
verification status, Haversine distance radius, and disease-to-specialty suggestions.
"""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from backend.models import HospitalInfo
from backend.services.hospital_service import (
    DISEASE_TO_SPECIALTY_MAP,
    EMERGENCY_WARNING,
    search_hospitals_service,
)

router = APIRouter()


@router.get("/specialties")
async def get_specialty_suggestions() -> Dict[str, Any]:
    """Return informational disease-to-specialty navigation mapping."""
    return {
        "disclaimer": (
            "General educational navigation suggestions only — not medical diagnoses or clinical referrals."
        ),
        "emergency_warning": EMERGENCY_WARNING,
        "mappings": DISEASE_TO_SPECIALTY_MAP,
    }


@router.get("/search", response_model=List[HospitalInfo])
async def search_hospitals(
    name: Optional[str] = Query(None, max_length=150),
    city: Optional[str] = Query(None, max_length=100),
    area: Optional[str] = Query(None, max_length=100),
    pin_code: Optional[str] = Query(None, max_length=20),
    specialty: Optional[str] = Query(None, max_length=100),
    hospital_type: Optional[str] = Query(None, max_length=100),
    emergency_services: Optional[bool] = Query(None),
    verification_status: Optional[str] = Query(None, pattern="^(all|verified|demo_unverified|unverified)$"),
    min_verified_rating: Optional[float] = Query(None, ge=0.0, le=5.0),
    user_lat: Optional[float] = Query(None, ge=-90.0, le=90.0),
    user_lon: Optional[float] = Query(None, ge=-180.0, le=180.0),
    radius_km: Optional[float] = Query(None, gt=0.0, le=500.0),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    """
    Search active hospitals by name, city, area, PIN code, specialty, hospital type,
    emergency flag, verification status, verified rating, and optional Haversine radius.
    """
    if (user_lat is None) ^ (user_lon is None):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Both user_lat and user_lon must be provided together for distance calculation.",
        )

    return search_hospitals_service(
        name=name,
        city=city,
        area=area,
        pin_code=pin_code,
        specialty=specialty,
        hospital_type=hospital_type,
        emergency_services=emergency_services,
        verification_status=verification_status,
        min_verified_rating=min_verified_rating,
        user_lat=user_lat,
        user_lon=user_lon,
        radius_km=radius_km,
        limit=limit,
        offset=offset,
    )
