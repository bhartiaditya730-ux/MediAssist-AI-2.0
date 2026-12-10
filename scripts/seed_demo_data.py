r"""
Idempotent Fictional Demo Data Seeder for MediAssist AI (Task 6).

Creates dedicated fictional demonstration accounts (Pune, India personas)
using real registration, admin doctor approval, ML prediction, chatbot RAG,
and patient consent workflows without touching any existing real user accounts.

Usage:
    .\venv\Scripts\python.exe scripts/seed_demo_data.py
    .\venv\Scripts\python.exe scripts/seed_demo_data.py --cleanup-demo --confirm
"""

import argparse
import os
import sys
from typing import Any, Dict, Optional

import requests

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from dotenv import load_dotenv
load_dotenv()

from backend.database import execute_query, get_connection
from backend.services.auth import hash_password

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
DEMO_PASSWORD = os.getenv("DEMO_USER_PASSWORD", "MediAssistDemo#2026")
DEMO_ADMIN_EMAIL = "admin.demo@example.com"
DEMO_ADMIN_PASSWORD = os.getenv("DEMO_ADMIN_PASSWORD", "MediAdminDemo#2026")

DEMO_PATIENTS = [
    {
        "name": "Aarav Sharma (Demo)",
        "email": "aarav.sharma.demo@example.com",
        "age": 24,
        "gender": "Male",
        "city": "Pune",
        "symptoms": ["Fatigue", "Increased thirst"],
        "severity": "Mild",
        "duration": "1 week",
        "medical_history": "Fictional demo patient from Pune. Family history of Type 2 Diabetes.",
        "current_medications": "None",
        "smoking": "Never",
        "exercise": "Moderate (3x/week)",
        "prediction_type": "diabetes",
        "prediction_features": {
            "Pregnancies": 0, "Glucose": 128, "BloodPressure": 76, "SkinThickness": 24,
            "Insulin": 95, "BMI": 25.4, "DiabetesPedigreeFunction": 0.42, "Age": 24,
        },
        "chat_question": "What lifestyle precautions help maintain healthy blood sugar levels?",
    },
    {
        "name": "Priya Deshmukh (Demo)",
        "email": "priya.deshmukh.demo@example.com",
        "age": 28,
        "gender": "Female",
        "city": "Pune",
        "symptoms": ["Mild chest discomfort", "Shortness of breath on exertion"],
        "severity": "Moderate",
        "duration": "4 days",
        "medical_history": "Fictional demo patient from Pune. Occasional stress-related palpitations.",
        "current_medications": "Vitamin D3",
        "smoking": "Never",
        "exercise": "Light",
        "prediction_type": "heart_disease",
        "model_choice": "combined",
        "prediction_features": {
            "age": 28, "sex": "Female", "cp": 2, "trestbps": 118, "chol": 195, "fbs": 0,
            "restecg": 0, "thalach": 162, "exang": 0, "oldpeak": 0.4, "slope": 1, "ca": 0, "thal": 3,
        },
        "chat_question": "What are key heart disease warning signs and preventive habits?",
    },
]

DEMO_DOCTORS = [
    {
        "name": "Dr. Neha Kulkarni (Demo)",
        "email": "neha.kulkarni.demo@example.com",
        "qualification": "MBBS, MD (Internal Medicine)",
        "specialization": "General Physician",
        "registration_number": "DEMO-MH-GP-2026-01",
        "registration_authority": "Maharashtra Medical Council (Fictional Demo)",
        "experience_years": 9,
        "contact_number": "+91-20-0000-0101",
        "clinic_address": "Demo Clinic, Shivajinagar, Pune, Maharashtra (Fictional)",
    },
    {
        "name": "Dr. Rahul Patil (Demo)",
        "email": "rahul.patil.demo@example.com",
        "qualification": "MBBS, MD, DM (Cardiology)",
        "specialization": "Cardiologist",
        "registration_number": "DEMO-MH-CARD-2026-02",
        "registration_authority": "Maharashtra Medical Council (Fictional Demo)",
        "experience_years": 12,
        "contact_number": "+91-20-0000-0102",
        "clinic_address": "Demo Heart Care, Kothrud, Pune, Maharashtra (Fictional)",
    },
]

DEMO_EMAILS = (
    [p["email"] for p in DEMO_PATIENTS]
    + [d["email"] for d in DEMO_DOCTORS]
    + [DEMO_ADMIN_EMAIL]
)


def _login(email: str, password: str) -> Optional[Dict[str, Any]]:
    r = requests.post(f"{BACKEND_URL}/api/users/login", json={"email": email, "password": password}, timeout=10)
    if r.status_code == 200:
        return r.json()
    return None


def _ensure_demo_admin_token() -> str:
    sess = _login(DEMO_ADMIN_EMAIL, DEMO_ADMIN_PASSWORD)
    if not sess:
        existing = execute_query("SELECT user_id FROM users WHERE LOWER(email) = %s", (DEMO_ADMIN_EMAIL,))
        if not existing:
            conn = get_connection()
            try:
                cur = conn.cursor()
                cur.execute(
                    "INSERT INTO users (name, email, password_hash, role, is_active) VALUES (%s, %s, %s, 'admin', 1)",
                    ("Demo Admin (Fictional)", DEMO_ADMIN_EMAIL, hash_password(DEMO_ADMIN_PASSWORD)),
                )
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()
        sess = _login(DEMO_ADMIN_EMAIL, DEMO_ADMIN_PASSWORD)
    if not sess or not sess.get("access_token"):
        raise RuntimeError("Could not authenticate demo admin account.")
    return sess["access_token"]


def seed_demo_data() -> None:
    admin_tok = _ensure_demo_admin_token()
    admin_hdr = {"Authorization": f"Bearer {admin_tok}"}

    patient_sessions: Dict[str, Dict[str, Any]] = {}
    for p in DEMO_PATIENTS:
        sess = _login(p["email"], DEMO_PASSWORD)
        if not sess:
            reg = requests.post(
                f"{BACKEND_URL}/api/users/register",
                json={"name": p["name"], "email": p["email"], "password": DEMO_PASSWORD},
                timeout=10,
            )
            if reg.status_code not in (200, 201):
                raise RuntimeError(f"Failed registering demo patient {p['email']}: {reg.text}")
            sess = _login(p["email"], DEMO_PASSWORD)
        uid = sess["user_id"]
        hdr = {"Authorization": f"Bearer {sess['access_token']}"}
        patient_sessions[p["email"]] = {"uid": uid, "hdr": hdr}

        # Idempotent health record
        h_existing = requests.get(f"{BACKEND_URL}/api/health/records/{uid}", headers=hdr, timeout=10).json()
        if not h_existing:
            requests.post(
                f"{BACKEND_URL}/api/health/save",
                headers=hdr,
                json={
                    "user_id": uid,
                    "age": p["age"],
                    "gender": p["gender"],
                    "symptoms": p["symptoms"],
                    "severity": p["severity"],
                    "duration": p["duration"],
                    "medical_history": p["medical_history"],
                    "current_medications": p["current_medications"],
                    "smoking": p["smoking"],
                    "exercise": p["exercise"],
                },
                timeout=10,
            ).raise_for_status()

        # Idempotent genuine ML prediction
        p_existing = requests.get(f"{BACKEND_URL}/api/prediction/history/{uid}", headers=hdr, timeout=10).json()
        if not p_existing:
            pred_payload = {
                "user_id": uid,
                "prediction_type": p["prediction_type"],
                "features": p["prediction_features"],
            }
            if p.get("model_choice"):
                pred_payload["model_choice"] = p["model_choice"]
            requests.post(
                f"{BACKEND_URL}/api/prediction/predict",
                headers=hdr,
                json=pred_payload,
                timeout=15,
            ).raise_for_status()

        # Idempotent RAG chatbot session
        c_existing = requests.get(f"{BACKEND_URL}/api/chatbot/sessions", params={"user_id": uid}, headers=hdr, timeout=10).json()
        if not c_existing:
            requests.post(
                f"{BACKEND_URL}/api/chatbot/chat",
                headers=hdr,
                json={"user_id": uid, "message": p["chat_question"]},
                timeout=20,
            ).raise_for_status()

    doctor_sessions: Dict[str, Dict[str, Any]] = {}
    for d in DEMO_DOCTORS:
        sess = _login(d["email"], DEMO_PASSWORD)
        if not sess:
            reg = requests.post(
                f"{BACKEND_URL}/api/doctor/register",
                json={**d, "password": DEMO_PASSWORD},
                timeout=10,
            )
            if reg.status_code not in (200, 201):
                raise RuntimeError(f"Failed registering demo doctor {d['email']}: {reg.text}")
            sess = _login(d["email"], DEMO_PASSWORD)
        hdr = {"Authorization": f"Bearer {sess['access_token']}"}
        doctor_sessions[d["email"]] = {"uid": sess["user_id"], "hdr": hdr}

    # Approve both demo doctors via Admin Portal API if pending
    pending_docs = requests.get(f"{BACKEND_URL}/api/admin/doctors/pending", headers=admin_hdr, timeout=10).json()
    for doc_row in pending_docs:
        if doc_row.get("email") in doctor_sessions and doc_row.get("verification_status") != "approved":
            requests.post(
                f"{BACKEND_URL}/api/admin/doctors/{doc_row['doctor_id']}/approve",
                headers=admin_hdr,
                json={"reason": "Approved fictional demo doctor for Task 6 demonstration."},
                timeout=10,
            ).raise_for_status()

    # Assignment 1: Dr. Neha Kulkarni -> Aarav Sharma (Approved Consent + Consultation Note)
    neha_hdr = doctor_sessions["neha.kulkarni.demo@example.com"]["hdr"]
    aarav_uid = patient_sessions["aarav.sharma.demo@example.com"]["uid"]
    aarav_hdr = patient_sessions["aarav.sharma.demo@example.com"]["hdr"]

    neha_assigns = requests.get(f"{BACKEND_URL}/api/doctor/assignments", headers=neha_hdr, timeout=10).json()
    if not any(a.get("patient_id") == aarav_uid for a in neha_assigns):
        requests.post(
            f"{BACKEND_URL}/api/doctor/assignments",
            headers=neha_hdr,
            json={"patient_email": "aarav.sharma.demo@example.com"},
            timeout=10,
        ).raise_for_status()

    aarav_reqs = requests.get(f"{BACKEND_URL}/api/patient/doctor-requests", headers=aarav_hdr, timeout=10).json()
    for rq in aarav_reqs:
        if rq.get("doctor_email") == "neha.kulkarni.demo@example.com" and rq.get("consent_status") == "pending":
            requests.post(
                f"{BACKEND_URL}/api/patient/doctor-requests/{rq['assignment_id']}/approve",
                headers=aarav_hdr,
                timeout=10,
            ).raise_for_status()

    neha_notes = requests.get(f"{BACKEND_URL}/api/doctor/consultations", headers=neha_hdr, timeout=10).json()
    if not any(n.get("patient_id") == aarav_uid for n in neha_notes):
        requests.post(
            f"{BACKEND_URL}/api/doctor/consultations",
            headers=neha_hdr,
            json={
                "patient_id": aarav_uid,
                "symptoms_recorded": "Mild fatigue and increased thirst (fictional demo).",
                "clinical_observations": "Baseline vitals stable; reviewed screening estimate.",
                "doctor_notes": "Recommend balanced diet, hydration, and routine fasting glucose follow-up.",
                "follow_up_recommendation": "Follow up in 4 weeks with lab report.",
            },
            timeout=10,
        ).raise_for_status()

    # Assignment 2: Dr. Rahul Patil -> Priya Deshmukh (Pending Consent for UI demonstration)
    rahul_hdr = doctor_sessions["rahul.patil.demo@example.com"]["hdr"]
    priya_uid = patient_sessions["priya.deshmukh.demo@example.com"]["uid"]
    rahul_assigns = requests.get(f"{BACKEND_URL}/api/doctor/assignments", headers=rahul_hdr, timeout=10).json()
    if not any(a.get("patient_id") == priya_uid for a in rahul_assigns):
        requests.post(
            f"{BACKEND_URL}/api/doctor/assignments",
            headers=rahul_hdr,
            json={"patient_email": "priya.deshmukh.demo@example.com"},
            timeout=10,
        ).raise_for_status()

    _print_verification_summary()


def _print_verification_summary() -> None:
    placeholders = ",".join(["%s"] * len(DEMO_EMAILS))
    demo_users = execute_query(
        f"SELECT user_id, name, email, role, is_active FROM users WHERE email IN ({placeholders}) ORDER BY user_id",
        tuple(DEMO_EMAILS),
    )
    uids = [u["user_id"] for u in demo_users]
    uid_ph = ",".join(["%s"] * len(uids)) if uids else "0"

    h_cnt = execute_query(f"SELECT COUNT(*) AS c FROM health_records WHERE user_id IN ({uid_ph})", tuple(uids))[0]["c"] if uids else 0
    p_cnt = execute_query(f"SELECT COUNT(*) AS c FROM prediction_history WHERE user_id IN ({uid_ph})", tuple(uids))[0]["c"] if uids else 0
    c_cnt = execute_query(f"SELECT COUNT(*) AS c FROM chat_sessions WHERE user_id IN ({uid_ph})", tuple(uids))[0]["c"] if uids else 0
    d_cnt = execute_query(f"SELECT COUNT(*) AS c FROM doctor_profiles WHERE user_id IN ({uid_ph})", tuple(uids))[0]["c"] if uids else 0
    a_cnt = execute_query(f"SELECT COUNT(*) AS c FROM doctor_patient_assignments WHERE patient_id IN ({uid_ph})", tuple(uids))[0]["c"] if uids else 0
    n_cnt = execute_query(f"SELECT COUNT(*) AS c FROM consultation_notes WHERE patient_id IN ({uid_ph})", tuple(uids))[0]["c"] if uids else 0
    hosp_demo = execute_query("SELECT COUNT(*) AS c FROM hospitals WHERE verification_status != 'verified'")[0]["c"]

    print("=== DEMO DATA VERIFICATION SUMMARY (Secrets Redacted) ===")
    for u in demo_users:
        print(f"User #{u['user_id']} | {u['role']} | {u['name']} | {u['email']} | active={u['is_active']}")
    print(f"Health records (demo): {h_cnt}")
    print(f"Prediction records (demo): {p_cnt}")
    print(f"Chatbot sessions (demo): {c_cnt}")
    print(f"Doctor profiles (demo): {d_cnt}")
    print(f"Doctor-patient assignments/consent (demo): {a_cnt}")
    print(f"Consultation notes (demo): {n_cnt}")
    print(f"Hospital demo listings (unverified): {hosp_demo}")


def cleanup_demo_data() -> None:
    """Safely remove ONLY records belonging to dedicated *.demo@example.com accounts."""
    placeholders = ",".join(["%s"] * len(DEMO_EMAILS))
    rows = execute_query(f"SELECT user_id FROM users WHERE email IN ({placeholders})", tuple(DEMO_EMAILS))
    uids = [r["user_id"] for r in rows]
    if not uids:
        print("No demo accounts found to clean up.")
        return

    uid_ph = ",".join(["%s"] * len(uids))
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(f"DELETE FROM consultation_notes WHERE patient_id IN ({uid_ph}) OR doctor_id IN (SELECT doctor_id FROM doctor_profiles WHERE user_id IN ({uid_ph}))", tuple(uids + uids))
        cur.execute(f"DELETE FROM doctor_patient_assignments WHERE patient_id IN ({uid_ph}) OR doctor_id IN (SELECT doctor_id FROM doctor_profiles WHERE user_id IN ({uid_ph}))", tuple(uids + uids))
        cur.execute(f"DELETE FROM chat_messages WHERE session_id IN (SELECT session_id FROM chat_sessions WHERE user_id IN ({uid_ph}))", tuple(uids))
        cur.execute(f"DELETE FROM chat_sessions WHERE user_id IN ({uid_ph})", tuple(uids))
        cur.execute(f"DELETE FROM prediction_history WHERE user_id IN ({uid_ph})", tuple(uids))
        cur.execute(f"DELETE FROM health_records WHERE user_id IN ({uid_ph})", tuple(uids))
        cur.execute(f"DELETE FROM doctor_profiles WHERE user_id IN ({uid_ph})", tuple(uids))
        cur.execute(f"DELETE FROM users WHERE user_id IN ({uid_ph})", tuple(uids))
        conn.commit()
        print(f"Cleaned up {len(uids)} dedicated demo user accounts and their owned records.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed or clean up fictional MediAssist AI demo data.")
    parser.add_argument("--cleanup-demo", action="store_true", help="Delete ONLY dedicated demo accounts and their owned rows.")
    parser.add_argument("--confirm", action="store_true", help="Required with --cleanup-demo to prevent accidental deletion.")
    args = parser.parse_args()

    if args.cleanup_demo:
        if not args.confirm:
            print("Refusing cleanup without --confirm flag.")
            sys.exit(1)
        cleanup_demo_data()
    else:
        seed_demo_data()
