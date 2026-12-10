"""
Doctor Portal & Consent-Gated Clinical Access Service.
"""

from typing import Any, Dict, List, Optional
from backend.database import execute_query, execute_update
from backend.services.audit_service import log_audit_event
from backend.services.auth import hash_password
from backend.services.rbac_service import verify_doctor_patient_consent


def register_doctor_account(
    name: str,
    email: str,
    password: str,
    qualification: str,
    specialization: str,
    registration_number: str,
    registration_authority: str,
    experience_years: int,
    clinic_address: str,
    contact_number: str,
) -> Dict[str, Any]:
    norm_email = email.strip().lower()
    if execute_query("SELECT user_id FROM users WHERE LOWER(email) = %s", (norm_email,)):
        raise ValueError("Email already registered.")
    if execute_query(
        "SELECT doctor_id FROM doctor_profiles WHERE registration_number = %s",
        (registration_number.strip(),),
    ):
        raise ValueError("Medical registration number is already registered.")

    pw_hash = hash_password(password)
    execute_update(
        "INSERT INTO users (name, email, password_hash, role, is_active, created_at) VALUES (%s, %s, %s, 'doctor', 1, NOW())",
        (name.strip(), norm_email, pw_hash),
    )
    uid = int(execute_query("SELECT user_id FROM users WHERE LOWER(email) = %s", (norm_email,))[0]["user_id"])

    execute_update(
        """
        INSERT INTO doctor_profiles (
            user_id, qualification, specialization, registration_number,
            registration_authority, experience_years, clinic_address,
            contact_number, verification_status
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'pending')
        """,
        (
            uid,
            qualification.strip(),
            specialization.strip(),
            registration_number.strip(),
            registration_authority.strip(),
            int(experience_years),
            clinic_address.strip(),
            contact_number.strip(),
        ),
    )
    doc = execute_query("SELECT doctor_id FROM doctor_profiles WHERE user_id = %s", (uid,))[0]
    log_audit_event(uid, "doctor", "doctor_register", "doctor_profiles", doc["doctor_id"], "success")
    return {
        "user_id": uid,
        "doctor_id": int(doc["doctor_id"]),
        "verification_status": "pending",
        "message": "Doctor registration submitted. Account requires administrator approval before accessing patient records.",
    }


def get_doctor_profile_by_user(user_id: int) -> Optional[Dict[str, Any]]:
    rows = execute_query(
        """
        SELECT d.*, u.name, u.email, u.is_active
        FROM doctor_profiles d
        JOIN users u ON d.user_id = u.user_id
        WHERE d.user_id = %s
        """,
        (user_id,),
    )
    if not rows:
        return None
    r = rows[0]
    for k in ("approved_at", "created_at", "updated_at"):
        r[k] = r[k].strftime("%Y-%m-%d %H:%M:%S") if r.get(k) else ""
    r["is_active"] = bool(r.get("is_active", 1))
    return r


def update_doctor_profile_by_user(
    user_id: int,
    qualification: Optional[str] = None,
    specialization: Optional[str] = None,
    experience_years: Optional[int] = None,
    clinic_address: Optional[str] = None,
    contact_number: Optional[str] = None,
) -> Dict[str, Any]:
    prof = get_doctor_profile_by_user(user_id)
    if not prof:
        raise LookupError("Doctor profile not found.")
    execute_update(
        """
        UPDATE doctor_profiles
        SET qualification = %s,
            specialization = %s,
            experience_years = %s,
            clinic_address = %s,
            contact_number = %s
        WHERE user_id = %s
        """,
        (
            (qualification or prof["qualification"]).strip(),
            (specialization or prof["specialization"]).strip(),
            int(experience_years) if experience_years is not None else int(prof["experience_years"]),
            (clinic_address or prof["clinic_address"]).strip(),
            (contact_number or prof["contact_number"]).strip(),
            user_id,
        ),
    )
    log_audit_event(user_id, "doctor", "doctor_profile_update", "doctor_profiles", prof["doctor_id"], "success")
    return get_doctor_profile_by_user(user_id)


def get_doctor_dashboard_stats(user_id: int) -> Dict[str, Any]:
    prof = get_doctor_profile_by_user(user_id)
    if not prof:
        raise LookupError("Doctor profile not found.")
    did = prof["doctor_id"]
    assigned_cnt = execute_query(
        """
        SELECT COUNT(*) AS c FROM doctor_patient_assignments
        WHERE doctor_id = %s AND assignment_status = 'approved' AND consent_status = 'approved'
        """,
        (did,),
    )[0]["c"]
    pending_cnt = execute_query(
        """
        SELECT COUNT(*) AS c FROM doctor_patient_assignments
        WHERE doctor_id = %s AND (assignment_status = 'pending' OR consent_status = 'pending')
        """,
        (did,),
    )[0]["c"]
    consult_cnt = execute_query(
        "SELECT COUNT(*) AS c FROM consultation_notes WHERE doctor_id = %s",
        (did,),
    )[0]["c"]
    return {
        "profile": prof,
        "assigned_patients_count": int(assigned_cnt),
        "pending_requests_count": int(pending_cnt),
        "consultations_count": int(consult_cnt),
    }


def create_assignment_request(doctor_id: int, doctor_user_id: int, patient_email: str) -> Dict[str, Any]:
    norm_email = patient_email.strip().lower()
    pat_rows = execute_query(
        "SELECT user_id, name, role, is_active FROM users WHERE LOWER(email) = %s",
        (norm_email,),
    )
    if not pat_rows or pat_rows[0]["role"] != "patient" or not bool(pat_rows[0]["is_active"]):
        raise LookupError("No active patient account found with that email address.")
    patient_id = int(pat_rows[0]["user_id"])

    existing = execute_query(
        """
        SELECT assignment_id, assignment_status, consent_status
        FROM doctor_patient_assignments
        WHERE doctor_id = %s AND patient_id = %s
          AND assignment_status IN ('pending', 'approved')
          AND consent_status IN ('pending', 'approved')
        """,
        (doctor_id, patient_id),
    )
    if existing:
        raise ValueError("An active or pending assignment request already exists for this patient.")

    execute_update(
        """
        INSERT INTO doctor_patient_assignments (
            doctor_id, patient_id, assigned_by, assignment_status, consent_status
        ) VALUES (%s, %s, %s, 'pending', 'pending')
        """,
        (doctor_id, patient_id, doctor_user_id),
    )
    aid = int(
        execute_query(
            "SELECT assignment_id FROM doctor_patient_assignments WHERE doctor_id = %s AND patient_id = %s ORDER BY assignment_id DESC LIMIT 1",
            (doctor_id, patient_id),
        )[0]["assignment_id"]
    )
    log_audit_event(doctor_user_id, "doctor", "assignment_request_created", "doctor_patient_assignments", aid, "success")
    return {"assignment_id": aid, "patient_id": patient_id, "status": "pending"}


def list_doctor_assignments(doctor_id: int) -> List[Dict[str, Any]]:
    rows = execute_query(
        """
        SELECT a.assignment_id, a.doctor_id, a.patient_id, u.name AS patient_name,
               u.email AS patient_email, a.assignment_status, a.consent_status,
               a.consent_given_at, a.consent_revoked_at, a.created_at
        FROM doctor_patient_assignments a
        JOIN users u ON a.patient_id = u.user_id
        WHERE a.doctor_id = %s
        ORDER BY a.created_at DESC
        """,
        (doctor_id,),
    )
    for r in rows:
        for k in ("consent_given_at", "consent_revoked_at", "created_at"):
            r[k] = r[k].strftime("%Y-%m-%d %H:%M:%S") if r.get(k) else ""
    return rows


def list_consented_patients(doctor_id: int) -> List[Dict[str, Any]]:
    rows = execute_query(
        """
        SELECT a.assignment_id, a.patient_id, u.name AS patient_name, u.email AS patient_email,
               a.consent_given_at
        FROM doctor_patient_assignments a
        JOIN users u ON a.patient_id = u.user_id
        WHERE a.doctor_id = %s
          AND a.assignment_status = 'approved'
          AND a.consent_status = 'approved'
          AND u.is_active = 1
        ORDER BY a.consent_given_at DESC
        """,
        (doctor_id,),
    )
    for r in rows:
        r["consent_given_at"] = r["consent_given_at"].strftime("%Y-%m-%d %H:%M:%S") if r.get("consent_given_at") else ""
    return rows


def get_consented_patient_records(doctor_id: int, doctor_user_id: int, patient_id: int) -> Dict[str, Any]:
    if not verify_doctor_patient_consent(doctor_id, patient_id):
        log_audit_event(
            doctor_user_id,
            "doctor",
            "protected_patient_record_access",
            "patient_records",
            patient_id,
            "denied_no_consent",
        )
        raise PermissionError("Access denied: active assignment and valid patient consent are required.")

    pat = execute_query("SELECT user_id, name, email, created_at FROM users WHERE user_id = %s", (patient_id,))
    if not pat:
        raise LookupError("Patient not found.")
    p_info = pat[0]
    p_info["created_at"] = p_info["created_at"].strftime("%Y-%m-%d %H:%M:%S") if p_info.get("created_at") else ""

    health_recs = execute_query(
        """
        SELECT record_id, age, gender, symptoms, duration, severity, medical_history,
               current_medications, smoking, alcohol, exercise, diet, created_at
        FROM health_records WHERE user_id = %s ORDER BY created_at DESC LIMIT 25
        """,
        (patient_id,),
    )
    for hr in health_recs:
        hr["created_at"] = hr["created_at"].strftime("%Y-%m-%d %H:%M:%S") if hr.get("created_at") else ""

    preds = execute_query(
        """
        SELECT history_id, predicted_disease, confidence, symptoms, risk_info, model_version, created_at
        FROM prediction_history WHERE user_id = %s ORDER BY created_at DESC LIMIT 25
        """,
        (patient_id,),
    )
    for pr in preds:
        pr["created_at"] = pr["created_at"].strftime("%Y-%m-%d %H:%M:%S") if pr.get("created_at") else ""

    notes = list_consultations_for_doctor(doctor_id, patient_id=patient_id)
    log_audit_event(doctor_user_id, "doctor", "protected_patient_record_access", "patient_records", patient_id, "success")
    return {
        "patient": p_info,
        "health_records": health_recs,
        "prediction_history": preds,
        "consultation_notes": notes,
    }


def create_consultation_note(
    doctor_id: int,
    doctor_user_id: int,
    patient_id: int,
    symptoms_recorded: str,
    clinical_observations: str,
    doctor_notes: str,
    follow_up_recommendation: str,
) -> int:
    if not verify_doctor_patient_consent(doctor_id, patient_id):
        log_audit_event(doctor_user_id, "doctor", "consultation_create", "consultation_notes", patient_id, "denied_no_consent")
        raise PermissionError("Cannot create consultation note without active assignment and patient consent.")

    execute_update(
        """
        INSERT INTO consultation_notes (
            doctor_id, patient_id, symptoms_recorded, clinical_observations,
            doctor_notes, follow_up_recommendation
        ) VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            doctor_id,
            patient_id,
            symptoms_recorded.strip(),
            clinical_observations.strip(),
            doctor_notes.strip(),
            follow_up_recommendation.strip(),
        ),
    )
    nid = int(
        execute_query(
            "SELECT note_id FROM consultation_notes WHERE doctor_id = %s AND patient_id = %s ORDER BY note_id DESC LIMIT 1",
            (doctor_id, patient_id),
        )[0]["note_id"]
    )
    log_audit_event(doctor_user_id, "doctor", "consultation_create", "consultation_notes", nid, "success")
    return nid


def update_consultation_note(
    doctor_id: int,
    doctor_user_id: int,
    note_id: int,
    clinical_observations: str,
    doctor_notes: str,
    follow_up_recommendation: str,
) -> None:
    rows = execute_query(
        "SELECT note_id, patient_id FROM consultation_notes WHERE note_id = %s AND doctor_id = %s",
        (note_id, doctor_id),
    )
    if not rows:
        raise LookupError("Consultation note not found or not authored by this doctor.")
    if not verify_doctor_patient_consent(doctor_id, int(rows[0]["patient_id"])):
        raise PermissionError("Patient consent is no longer active.")

    execute_update(
        """
        UPDATE consultation_notes
        SET clinical_observations = %s, doctor_notes = %s, follow_up_recommendation = %s
        WHERE note_id = %s AND doctor_id = %s
        """,
        (clinical_observations.strip(), doctor_notes.strip(), follow_up_recommendation.strip(), note_id, doctor_id),
    )
    log_audit_event(doctor_user_id, "doctor", "consultation_update", "consultation_notes", note_id, "success")


def list_consultations_for_doctor(doctor_id: int, patient_id: Optional[int] = None) -> List[Dict[str, Any]]:
    if patient_id is not None:
        rows = execute_query(
            """
            SELECT c.*, u.name AS patient_name
            FROM consultation_notes c
            JOIN users u ON c.patient_id = u.user_id
            WHERE c.doctor_id = %s AND c.patient_id = %s
            ORDER BY c.consultation_date DESC
            """,
            (doctor_id, patient_id),
        )
    else:
        rows = execute_query(
            """
            SELECT c.*, u.name AS patient_name
            FROM consultation_notes c
            JOIN users u ON c.patient_id = u.user_id
            JOIN doctor_patient_assignments a
              ON a.doctor_id = c.doctor_id AND a.patient_id = c.patient_id
            WHERE c.doctor_id = %s
              AND a.assignment_status = 'approved'
              AND a.consent_status = 'approved'
            ORDER BY c.consultation_date DESC
            """,
            (doctor_id,),
        )
    for r in rows:
        for k in ("consultation_date", "created_at", "updated_at"):
            r[k] = r[k].strftime("%Y-%m-%d %H:%M:%S") if r.get(k) else ""
    return rows
