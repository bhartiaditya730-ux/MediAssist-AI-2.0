"""
Task 4.1 Security Hardening Regression Suite.
Verifies legacy endpoint authentication, cross-user/RBAC/consent isolation,
inactive user rejection, and persistent MySQL token revocation.
"""

import os
import sys
import requests

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from backend.database import execute_query, execute_update
from backend.services.auth import hash_password

BACKEND_URL = "http://127.0.0.1:8000"
PASS = "Hardening#2026"
EM_A = "sec.pat.a@example.com"
EM_B = "sec.pat.b@example.com"
EM_D = "sec.doc@example.com"
EM_ADM = "sec.adm@example.com"


def _cleanup() -> None:
    for em in (EM_A, EM_B, EM_D, EM_ADM):
        for r in execute_query("SELECT user_id FROM users WHERE LOWER(email)=%s", (em,)):
            uid = r["user_id"]
            execute_update("DELETE FROM doctor_patient_assignments WHERE patient_id=%s", (uid,))
            execute_update("DELETE FROM doctor_profiles WHERE user_id=%s", (uid,))
            execute_update("DELETE FROM prediction_history WHERE user_id=%s", (uid,))
            execute_update("DELETE FROM health_records WHERE user_id=%s", (uid,))
            execute_update("DELETE FROM users WHERE user_id=%s", (uid,))


def _login(em: str) -> dict:
    r = requests.post(f"{BACKEND_URL}/api/users/login", json={"email": em, "password": PASS}, timeout=15)
    assert r.status_code == 200, r.text
    return r.json()


def run_tests() -> None:
    _cleanup()
    try:
        # Setup accounts
        requests.post(f"{BACKEND_URL}/api/users/register", json={"name": "Sec Pat A", "email": EM_A, "password": PASS}, timeout=20)
        requests.post(f"{BACKEND_URL}/api/users/register", json={"name": "Sec Pat B", "email": EM_B, "password": PASS}, timeout=20)
        r_doc = requests.post(
            f"{BACKEND_URL}/api/doctor/register",
            json={
                "name": "Sec Doc", "email": EM_D, "password": PASS, "qualification": "MD",
                "specialization": "Cardiology", "registration_number": "SEC-REG-401",
                "registration_authority": "Board", "experience_years": 6,
                "clinic_address": "10 Care St", "contact_number": "+1-555-0140",
            },
            timeout=20,
        )
        doc_id = r_doc.json()["doctor_id"]
        execute_update("INSERT INTO users (name, email, password_hash, role, is_active) VALUES (%s, %s, %s, 'admin', 1)", ("Sec Adm", EM_ADM, hash_password(PASS)))

        pa = _login(EM_A)
        pb = _login(EM_B)
        doc = _login(EM_D)
        adm = _login(EM_ADM)

        h_pa = {"Authorization": f"Bearer {pa['access_token']}"}
        h_pb = {"Authorization": f"Bearer {pb['access_token']}"}
        h_doc = {"Authorization": f"Bearer {doc['access_token']}"}
        h_adm = {"Authorization": f"Bearer {adm['access_token']}"}

        # 1. Unauthenticated access to legacy endpoints -> 401
        assert requests.get(f"{BACKEND_URL}/api/health/records/{pa['user_id']}", timeout=5).status_code == 401
        assert requests.get(f"{BACKEND_URL}/api/prediction/history/{pa['user_id']}", timeout=5).status_code == 401
        assert requests.post(f"{BACKEND_URL}/api/health/save", json={"user_id": pa["user_id"], "age": 30, "gender": "Male", "symptoms": [], "duration": "1-3 days", "severity": "Mild"}, timeout=5).status_code == 401
        assert requests.post(f"{BACKEND_URL}/api/prediction/predict", json={"user_id": pa["user_id"], "prediction_type": "diabetes", "features": {}}, timeout=5).status_code == 401
        print("[PASS] 01. Unauthenticated access to legacy health & prediction endpoints rejected (401)")

        # 2. Patient A -> Patient B records/history -> 403
        assert requests.get(f"{BACKEND_URL}/api/health/records/{pb['user_id']}", headers=h_pa, timeout=5).status_code == 403
        assert requests.get(f"{BACKEND_URL}/api/prediction/history/{pb['user_id']}", headers=h_pa, timeout=5).status_code == 403
        assert requests.post(f"{BACKEND_URL}/api/health/save", headers=h_pa, json={"user_id": pb["user_id"], "age": 30, "gender": "Male", "symptoms": [], "duration": "1-3 days", "severity": "Mild"}, timeout=5).status_code == 403
        print("[PASS] 02. Cross-patient access rejected (403)")

        # 3. Admin clinical access denied by default -> 403
        assert requests.get(f"{BACKEND_URL}/api/health/records/{pa['user_id']}", headers=h_adm, timeout=5).status_code == 403
        assert requests.get(f"{BACKEND_URL}/api/prediction/history/{pa['user_id']}", headers=h_adm, timeout=5).status_code == 403
        print("[PASS] 03. Admin default clinical record access denied (403)")

        # 4. Unapproved doctor -> 403; approved without consent -> 403; approved + consent -> 200; revoked -> 403
        assert requests.get(f"{BACKEND_URL}/api/health/records/{pa['user_id']}", headers=h_doc, timeout=5).status_code == 403
        assert requests.post(f"{BACKEND_URL}/api/admin/doctors/{doc_id}/approve", json={"reason": "ok"}, headers=h_adm, timeout=5).status_code == 200
        assert requests.get(f"{BACKEND_URL}/api/health/records/{pa['user_id']}", headers=h_doc, timeout=5).status_code == 403

        aid = requests.post(f"{BACKEND_URL}/api/doctor/assignments", json={"patient_email": EM_A}, headers=h_doc, timeout=5).json()["assignment_id"]
        assert requests.post(f"{BACKEND_URL}/api/patient/doctor-requests/{aid}/approve", headers=h_pa, timeout=5).status_code == 200
        assert requests.get(f"{BACKEND_URL}/api/health/records/{pa['user_id']}", headers=h_doc, timeout=5).status_code == 200
        assert requests.get(f"{BACKEND_URL}/api/prediction/history/{pa['user_id']}", headers=h_doc, timeout=5).status_code == 200

        assert requests.post(f"{BACKEND_URL}/api/patient/consent/{aid}/revoke", headers=h_pa, timeout=5).status_code == 200
        assert requests.get(f"{BACKEND_URL}/api/health/records/{pa['user_id']}", headers=h_doc, timeout=5).status_code == 403
        assert requests.get(f"{BACKEND_URL}/api/prediction/history/{pa['user_id']}", headers=h_doc, timeout=5).status_code == 403
        print("[PASS] 04. Doctor approval & consent lifecycle enforced on legacy endpoints")

        # 5. Inactive user blocked on protected API -> 403
        assert requests.patch(f"{BACKEND_URL}/api/admin/users/{pb['user_id']}/status", json={"is_active": False}, headers=h_adm, timeout=5).status_code == 200
        assert requests.get(f"{BACKEND_URL}/api/health/records/{pb['user_id']}", headers=h_pb, timeout=5).status_code == 403
        print("[PASS] 05. Inactive user blocked on protected endpoints (403)")

        # 6. Persistent token revocation in MySQL
        assert requests.post(f"{BACKEND_URL}/api/users/logout", headers=h_pa, timeout=5).status_code == 200
        rev_cnt = execute_query("SELECT COUNT(1) AS c FROM revoked_tokens")[0]["c"]
        assert rev_cnt >= 1
        assert requests.get(f"{BACKEND_URL}/api/health/records/{pa['user_id']}", headers=h_pa, timeout=5).status_code == 401
        print("[PASS] 06. Logout persisted token revocation to MySQL revoked_tokens (401)")

    finally:
        _cleanup()
        print("[CLEANUP] Removed temporary security test accounts.")


if __name__ == "__main__":
    run_tests()
    print("\nALL SECURITY HARDENING TESTS PASSED SUCCESSFULLY.")
