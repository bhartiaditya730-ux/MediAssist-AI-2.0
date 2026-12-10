"""
E2E Test Suite for Task 3: Smart Hospital Finder.
"""

import os
import sys
import requests
from streamlit.testing.v1 import AppTest

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from backend.services.hospital_service import haversine_km

BACKEND_URL = "http://127.0.0.1:8000"


def run_tests() -> None:
    # 1. Disease-to-specialty endpoint
    sp = requests.get(f"{BACKEND_URL}/api/hospitals/specialties", timeout=5)
    assert sp.status_code == 200
    assert len(sp.json()["mappings"]) >= 6
    print("[PASS] Disease-to-Specialty Mapping Endpoint")

    # 2. Backward-compatible search (city=New York)
    r_ny = requests.get(f"{BACKEND_URL}/api/hospitals/search", params={"city": "New York"}, timeout=5)
    assert r_ny.status_code == 200
    ny_rows = r_ny.json()
    assert len(ny_rows) >= 2
    assert all(h["is_demo"] is True and h["verification_status"] == "demo_unverified" for h in ny_rows)
    print(f"[PASS] Backward-Compatible City Search & Demo Labeling ({len(ny_rows)} New York rows)")

    # 3. Multi-filter (city + specialty + emergency_services=true)
    r_em = requests.get(
        f"{BACKEND_URL}/api/hospitals/search",
        params={"city": "New York", "specialty": "Cardiology", "emergency_services": True},
        timeout=5,
    )
    assert r_em.status_code == 200
    em_rows = r_em.json()
    assert len(em_rows) >= 1 and all(h["emergency_services"] is True for h in em_rows)
    print(f"[PASS] Multi-Filter + Emergency Flag Search ({len(em_rows)} match)")

    # 4. Empty search returns clean []
    r_empty = requests.get(f"{BACKEND_URL}/api/hospitals/search", params={"city": "NoSuchCityXYZ"}, timeout=5)
    assert r_empty.status_code == 200 and r_empty.json() == []
    print("[PASS] Clean Empty Search Handling")

    # 5. Haversine unit check & invalid partial coordinates -> 422
    dist = haversine_km(40.7128, -74.0060, 40.7306, -73.9352)
    assert 5.0 <= dist <= 8.0, f"Unexpected Haversine distance: {dist}"
    r_bad = requests.get(f"{BACKEND_URL}/api/hospitals/search", params={"user_lat": 40.7128}, timeout=5)
    assert r_bad.status_code == 422
    print(f"[PASS] Haversine Distance ({dist} km) & Partial-Coordinate 422 Validation")

    # 6. Streamlit AppTest on hospitals.py
    at = AppTest.from_file(os.path.join(PROJECT_ROOT, "frontend/pages/hospitals.py"), default_timeout=15).run()
    assert not at.exception, f"Hospitals UI exception: {at.exception}"
    assert len(at.error) >= 1  # Emergency notice banner
    print("[PASS] Streamlit AppTest for upgraded hospitals.py")


if __name__ == "__main__":
    run_tests()
    print("\nALL SMART HOSPITAL FINDER TESTS PASSED SUCCESSFULLY.")
