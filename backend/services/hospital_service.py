"""
Smart Hospital Finder Service
Provides disease-to-specialty educational mapping, Haversine distance calculation,
and multi-filter parameterized MySQL hospital search.
"""

import math
from typing import Any, Dict, List, Optional
from backend.database import execute_query

EMERGENCY_WARNING = (
    "For life-threatening emergencies, contact local emergency services immediately. "
    "This directory does not confirm real-time emergency capacity."
)

DISEASE_TO_SPECIALTY_MAP: List[Dict[str, str]] = [
    {
        "topic": "Heart Disease / Cardiovascular",
        "suggested_specialty": "Cardiology",
        "notes": "General navigation suggestion for cardiovascular or blood-pressure concerns; not a medical diagnosis or referral.",
    },
    {
        "topic": "Diabetes / Metabolic",
        "suggested_specialty": "Endocrinology",
        "notes": "Endocrinology / Diabetology focuses on blood glucose and metabolic care (Internal Medicine may also assist).",
    },
    {
        "topic": "Kidney Disease / Renal",
        "suggested_specialty": "Nephrology",
        "notes": "Nephrology focuses on kidney function and chronic kidney disease management.",
    },
    {
        "topic": "Liver Disease / Hepatic",
        "suggested_specialty": "Gastroenterology",
        "notes": "Gastroenterology / Hepatology addresses digestive and liver conditions.",
    },
    {
        "topic": "Bone & Joint Conditions",
        "suggested_specialty": "Orthopedics",
        "notes": "Orthopedics covers musculoskeletal, bone, and joint care.",
    },
    {
        "topic": "Neurological Conditions",
        "suggested_specialty": "Neurology",
        "notes": "Neurology addresses brain, nerve, and neurological conditions.",
    },
    {
        "topic": "Cancer / Oncology",
        "suggested_specialty": "Oncology",
        "notes": "Oncology specializes in cancer screening and treatment.",
    },
    {
        "topic": "General / Primary Care",
        "suggested_specialty": "Internal Medicine",
        "notes": "Internal Medicine or Family Medicine provides general primary evaluation.",
    },
]


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute great-circle distance in kilometers between two WGS84 coordinates."""
    r_earth = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return round(2.0 * r_earth * math.asin(math.sqrt(a)), 2)


def search_hospitals_service(
    name: Optional[str] = None,
    city: Optional[str] = None,
    area: Optional[str] = None,
    pin_code: Optional[str] = None,
    specialty: Optional[str] = None,
    hospital_type: Optional[str] = None,
    emergency_services: Optional[bool] = None,
    verification_status: Optional[str] = None,
    min_verified_rating: Optional[float] = None,
    user_lat: Optional[float] = None,
    user_lon: Optional[float] = None,
    radius_km: Optional[float] = None,
    limit: int = 50,
    offset: int = 0,
) -> List[Dict[str, Any]]:
    """Query active hospitals with parameterized filters and optional Haversine radius."""
    conditions = ["is_active = 1"]
    params: List[Any] = []

    if name and name.strip():
        conditions.append("LOWER(name) LIKE %s")
        params.append(f"%{name.strip().lower()}%")

    if city and city.strip():
        conditions.append("LOWER(city) LIKE %s")
        params.append(f"%{city.strip().lower()}%")

    if area and area.strip():
        conditions.append("LOWER(COALESCE(area, '')) LIKE %s")
        params.append(f"%{area.strip().lower()}%")

    if pin_code and pin_code.strip():
        conditions.append("TRIM(COALESCE(pin_code, '')) = %s")
        params.append(pin_code.strip())

    if specialty and specialty.strip():
        conditions.append("LOWER(COALESCE(specialties, '')) LIKE %s")
        params.append(f"%{specialty.strip().lower()}%")

    if hospital_type and hospital_type.strip():
        conditions.append("LOWER(COALESCE(hospital_type, '')) LIKE %s")
        params.append(f"%{hospital_type.strip().lower()}%")

    if emergency_services is True:
        conditions.append("emergency_services = 1")
    elif emergency_services is False:
        conditions.append("(emergency_services = 0 OR emergency_services IS NULL)")

    if verification_status and verification_status != "all":
        conditions.append("verification_status = %s")
        params.append(verification_status)

    if min_verified_rating is not None:
        conditions.append("verification_status = 'verified' AND rating >= %s")
        params.append(float(min_verified_rating))

    query = f"""
    SELECT hospital_id, name, address, area, city, state, pin_code,
           contact, email, website, specialties, emergency_services, rating,
           latitude, longitude, hospital_type, services, facilities,
           is_demo, verification_status, source_name, source_url
    FROM hospitals
    WHERE {' AND '.join(conditions)}
    ORDER BY (verification_status = 'verified') DESC, hospital_id ASC
    LIMIT %s OFFSET %s
    """
    params.extend([int(limit), int(offset)])

    rows = execute_query(query, tuple(params))

    results: List[Dict[str, Any]] = []
    for r in rows:
        lat_val = float(r["latitude"]) if r.get("latitude") is not None else None
        lon_val = float(r["longitude"]) if r.get("longitude") is not None else None
        rating_val = float(r["rating"]) if r.get("rating") is not None else None
        is_demo = bool(r.get("is_demo", 1))
        verif = r.get("verification_status") or ("demo_unverified" if is_demo else "unverified")

        dist_km: Optional[float] = None
        if user_lat is not None and user_lon is not None and lat_val is not None and lon_val is not None:
            dist_km = haversine_km(user_lat, user_lon, lat_val, lon_val)

        if radius_km is not None and user_lat is not None and user_lon is not None:
            if dist_km is None or dist_km > float(radius_km):
                continue

        results.append(
            {
                "hospital_id": r["hospital_id"],
                "name": r["name"],
                "address": r["address"],
                "area": r.get("area") or "",
                "city": r["city"],
                "state": r.get("state") or "",
                "pin_code": r.get("pin_code") or "",
                "contact": r.get("contact") or "",
                "email": r.get("email") or "",
                "website": r.get("website") or "",
                "specialties": r.get("specialties") or "",
                "emergency_services": bool(r["emergency_services"]) if r.get("emergency_services") is not None else None,
                "rating": rating_val,
                "rating_is_demo": is_demo or verif != "verified",
                "latitude": lat_val,
                "longitude": lon_val,
                "hospital_type": r.get("hospital_type") or "",
                "services": r.get("services") or "",
                "facilities": r.get("facilities") or "",
                "is_demo": is_demo,
                "verification_status": verif,
                "source_name": r.get("source_name") or "",
                "source_url": r.get("source_url") or "",
                "distance_km": dist_km,
            }
        )

    if user_lat is not None and user_lon is not None:
        results.sort(key=lambda x: (x["distance_km"] is None, x["distance_km"] or 999999.0))

    return results
