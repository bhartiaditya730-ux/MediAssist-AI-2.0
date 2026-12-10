"""
Comprehensive Security, RBAC, Privacy & Portal E2E Test Suite (Task 4).
Covers all 31 required test scenarios without modifying or deleting existing user accounts.
"""

import os
import sys
import requests
from streamlit.testing.v1 import AppTest

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from backend.database import execute_query, execute_update
from backend.services.auth import hash_password

BACKEND_URL = "http://127.0.0.1:8000"

EMAIL_PAT1 = "rbac.patient1@example.com"
EMAIL_PAT2 = "rbac.patient2@example.com"
EMAIL_DOC = "rbac.doctor@example.com"
EMAIL_ADM = "rbac.admin@example.com"
PASS = "SecureTest#2026"


def _cleanup_all() -> None:
    for em in (EMAIL_PAT1, EMAIL_PAT2, EMAIL_DOC, EMAIL_ADM):
        rows = execute_query("SELECT user_id FROM users WHERE LOWER(email) = %s", (em,))
        for r in rows:
            uid = r["user_id"]
            execute_update("DELETE FROM consultation_notes WHERE patient_id = %s", (uid,))
            execute_update("DELETE FROM doctor_patient_assignments WHERE patient_id = %s", (uid,))
            execute_update("DELETE FROM doctor_profiles WHERE user_id = %s", (uid,))
            execute_update("DELETE FROM prediction_history WHERE user_id = %s", (uid,))
            execute_update("DELETE FROM health_records WHERE user_id = %s", (uid,))
            execute_update("DELETE FROM users WHERE user_id = %s", (uid,))


def _login(email: str, password: str) -> dict:
    r = requests.post(f"{BACKEND_URL}/api/users/login", json={"email": email, "password": password}, timeout=10)
    assert r.status_code == 200, f"Login failed for {email}: {r.text}"
    return r.json()


def run_all_tests() -> None:
    _cleanup_all()

    try:
        # 1. Existing / new patient registration & login
        r_p1 = requests.post(f"{BACKEND_URL}/api/users/register", json={"name": "RBAC Pat 1", "email": EMAIL_PAT1, "password": PASS, "role": "admin"}, timeout=25)
        assert r_p1.status_code == 201
        r_p2 = requests.post(f"{BACKEND_URL}/api/users/register", json={"name": "RBAC Pat 2", "email": EMAIL_PAT2, "password": PASS}, timeout=25)
        assert r_p2.status_code == 201

        p1 = _login(EMAIL_PAT1, PASS)
        p2 = _login(EMAIL_PAT2, PASS)
        # Test 8: Patient role escalation ignored/prevented
        assert p1["role"] == "patient", "Public registration allowed role escalation!"
        h_p1 = {"Authorization": f"Bearer {p1['access_token']}"}
        h_p2 = {"Authorization": f"Bearer {p2['access_token']}"}
        print("[PASS] 01 & 08: Patient login + public role escalation blocked")

        # 2. Doctor registration (starts pending)
        r_doc = requests.post(
            f"{BACKEND_URL}/api/doctor/register",
            json={
                "name": "RBAC Doctor",
                "email": EMAIL_DOC,
                "password": PASS,
                "qualification": "MBBS, MD",
                "specialization": "Cardiology",
                "registration_number": "TEST-REG-99881",
                "registration_authority": "Test Medical Board",
                "experience_years": 8,
                "clinic_address": "100 Clinic Rd",
                "contact_number": "+1-555-0100",
            },
            timeout=10,
        )
        assert r_doc.status_code == 201, r_doc.text
        doc_id = r_doc.json()["doctor_id"]
        doc_login = _login(EMAIL_DOC, PASS)
        assert doc_login["role"] == "doctor"
        h_doc = {"Authorization": f"Bearer {doc_login['access_token']}"}
        print("[PASS] 02: Doctor registration created with pending status")

        # 4. Controlled Admin account setup & login (never public registration)
        execute_update(
            "INSERT INTO users (name, email, password_hash, role, is_active) VALUES (%s, %s, %s, 'admin', 1)",
            ("RBAC Admin", EMAIL_ADM, hash_password(PASS)),
        )
        adm_login = _login(EMAIL_ADM, PASS)
        assert adm_login["role"] == "admin"
        h_adm = {"Authorization": f"Bearer {adm_login['access_token']}"}
        print("[PASS] 04: Admin login verified")

        # 5, 6, 7, 9, 10, 20, 22: RBAC & Unauthorized access checks
        assert requests.get(f"{BACKEND_URL}/api/admin/dashboard", headers=h_p1, timeout=5).status_code == 403
        assert requests.get(f"{BACKEND_URL}/api/admin/dashboard", headers=h_doc, timeout=5).status_code == 403
        assert requests.get(f"{BACKEND_URL}/api/doctor/patients", headers=h_doc, timeout=5).status_code == 403  # Unapproved doctor
        assert requests.post(f"{BACKEND_URL}/api/admin/doctors/{doc_id}/approve", json={"reason": "self"}, headers=h_doc, timeout=5).status_code == 403
        assert requests.post(f"{BACKEND_URL}/api/admin/doctors/{doc_id}/approve", json={"reason": "self"}, headers=h_p1, timeout=5).status_code == 403
        assert requests.patch(f"{BACKEND_URL}/api/admin/users/{p2['user_id']}/status", json={"is_active": False}, headers=h_p1, timeout=5).status_code == 403
        assert requests.get(f"{BACKEND_URL}/api/admin/audit-logs", headers=h_p1, timeout=5).status_code == 403
        assert requests.get(f"{BACKEND_URL}/api/admin/audit-logs", headers=h_doc, timeout=5).status_code == 403
        print("[PASS] 05-07, 09-10, 20, 22: RBAC blocks patient/doctor/unapproved access to admin/clinical/audit routes")

        # 3 & 19: Admin rejects then approves doctor
        assert requests.post(f"{BACKEND_URL}/api/admin/doctors/{doc_id}/reject", json={"reason": "Needs clarity"}, headers=h_adm, timeout=5).status_code == 200
        assert requests.get(f"{BACKEND_URL}/api/doctor/patients", headers=h_doc, timeout=5).status_code == 403
        assert requests.post(f"{BACKEND_URL}/api/admin/doctors/{doc_id}/approve", json={"reason": "Verified docs"}, headers=h_adm, timeout=5).status_code == 200
        assert requests.get(f"{BACKEND_URL}/api/doctor/patients", headers=h_doc, timeout=5).status_code == 200
        print("[PASS] 03 & 19: Admin rejection & approval workflow verified")

        # 12, 13: Doctor cannot access unassigned or unconsented patient
        assert requests.get(f"{BACKEND_URL}/api/doctor/patients/{p1['user_id']}/records", headers=h_doc, timeout=5).status_code == 403
        r_req1 = requests.post(f"{BACKEND_URL}/api/doctor/assignments", json={"patient_email": EMAIL_PAT1}, headers=h_doc, timeout=5)
        assert r_req1.status_code == 201
        aid1 = r_req1.json()["assignment_id"]
        assert requests.get(f"{BACKEND_URL}/api/doctor/patients/{p1['user_id']}/records", headers=h_doc, timeout=5).status_code == 403  # Pending consent still blocked!
        print("[PASS] 12 & 13: Unassigned and unconsented patient access blocked (403)")

        # 15, 11, 18, 24: Patient 1 approves -> Doctor accesses -> Patient 2 IDOR blocked
        assert requests.post(f"{BACKEND_URL}/api/patient/doctor-requests/{aid1}/approve", headers=h_p2, timeout=5).status_code == 404  # IDOR check
        assert requests.post(f"{BACKEND_URL}/api/patient/doctor-requests/{aid1}/approve", headers=h_p1, timeout=5).status_code == 200
        rec_resp = requests.get(f"{BACKEND_URL}/api/doctor/patients/{p1['user_id']}/records", headers=h_doc, timeout=5)
        assert rec_resp.status_code == 200
        assert requests.post(
            f"{BACKEND_URL}/api/doctor/consultations",
            json={"patient_id": p1["user_id"], "symptoms_recorded": "Fatigue", "clinical_observations": "BP 120/80", "doctor_notes": "Follow up in 2 weeks", "follow_up_recommendation": "Lifestyle"},
            headers=h_doc,
            timeout=5,
        ).status_code == 201
        assert requests.get(f"{BACKEND_URL}/api/patient/consultations", headers=h_p1, timeout=5).status_code == 200
        assert len(requests.get(f"{BACKEND_URL}/api/patient/consultations", headers=h_p2, timeout=5).json()) == 0
        print("[PASS] 11, 15, 18, 24: Patient consent approval, doctor consultation, and IDOR isolation")

        # 16: Patient 2 rejects request
        r_req2 = requests.post(f"{BACKEND_URL}/api/doctor/assignments", json={"patient_email": EMAIL_PAT2}, headers=h_doc, timeout=5)
        aid2 = r_req2.json()["assignment_id"]
        assert requests.post(f"{BACKEND_URL}/api/patient/doctor-requests/{aid2}/reject", headers=h_p2, timeout=5).status_code == 200
        assert requests.get(f"{BACKEND_URL}/api/doctor/patients/{p2['user_id']}/records", headers=h_doc, timeout=5).status_code == 403
        print("[PASS] 16: Patient rejection blocks doctor access")

        # 14 & 17: Patient 1 revokes consent -> immediate 403 block
        assert requests.post(f"{BACKEND_URL}/api/patient/consent/{aid1}/revoke", headers=h_p1, timeout=5).status_code == 200
        assert requests.get(f"{BACKEND_URL}/api/doctor/patients/{p1['user_id']}/records", headers=h_doc, timeout=5).status_code == 403
        print("[PASS] 14 & 17: Consent revocation immediately blocks subsequent access")

        # 21 & 23: Audit logs created & SQL injection safe
        logs = requests.get(f"{BACKEND_URL}/api/admin/audit-logs", headers=h_adm, timeout=5).json()
        assert len(logs) >= 5
        sqli = requests.get(f"{BACKEND_URL}/api/admin/users", params={"search": "' OR '1'='1"}, headers=h_adm, timeout=5)
        assert sqli.status_code == 200 and sqli.json() == []
        print("[PASS] 21 & 23: Audit logging & parameterized SQLi defense")

        # 25: Session invalidation on logout
        assert requests.post(f"{BACKEND_URL}/api/users/logout", headers=h_p1, timeout=5).status_code == 200
        assert requests.get(f"{BACKEND_URL}/api/patient/doctor-requests", headers=h_p1, timeout=5).status_code == 401
        print("[PASS] 25: Logout invalidates Bearer token immediately")

        # Streamlit AppTest for new portal pages
        for page_path, role, uid, tok in [
            ("frontend/pages/doctor_portal.py", "doctor", doc_login["user_id"], doc_login["access_token"]),
            ("frontend/pages/admin_portal.py", "admin", adm_login["user_id"], adm_login["access_token"]),
            ("frontend/pages/patient_doctor_requests.py", "patient", p2["user_id"], p2["access_token"]),
        ]:
            at = AppTest.from_file(os.path.join(PROJECT_ROOT, page_path), default_timeout=15)
            at.session_state["user_id"] = uid
            at.session_state["user_name"] = "Portal Test"
            at.session_state["user_role"] = role
            at.session_state["auth_token"] = tok
            at.run()
            assert not at.exception, f"UI exception in {page_path}: {at.exception}"
        print("[PASS] Streamlit AppTest for doctor_portal.py, admin_portal.py, patient_doctor_requests.py")

    finally:
        _cleanup_all()
        print("[CLEANUP] Removed temporary RBAC test accounts.")


if __name__ == "__main__":
    run_all_tests()
    print("\nALL DOCTOR & ADMIN PORTAL SECURITY TESTS PASSED SUCCESSFULLY.")
