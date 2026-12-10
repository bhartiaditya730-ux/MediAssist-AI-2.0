"""
Patient Consent & Consultation Viewing Routes.
Strictly enforces authenticated patient ownership from Bearer token.
"""

from typing import Any, Dict, List
from fastapi import APIRouter, Depends, HTTPException, status

from backend.database import execute_query, execute_update
from backend.services.audit_service import log_audit_event
from backend.services.rbac_service import require_roles

router = APIRouter()


@router.get("/doctors")
async def list_approved_doctors_directory(
    current_user: Dict[str, Any] = Depends(require_roles("patient")),
) -> List[Dict[str, Any]]:
    """List verified, active approved doctors for the patient-facing directory."""
    return execute_query(
        """
        SELECT d.doctor_id, u.name AS doctor_name, d.qualification, d.specialization,
               d.registration_authority, d.experience_years, d.clinic_address, d.verification_status
        FROM doctor_profiles d
        JOIN users u ON d.user_id = u.user_id
        WHERE d.verification_status = 'approved' AND u.is_active = 1
        ORDER BY u.name ASC
        """
    )


@router.get("/doctor-requests")
async def get_my_doctor_requests(current_user: Dict[str, Any] = Depends(require_roles("patient"))) -> List[Dict[str, Any]]:
    """List doctor assignment requests and active doctor links for the authenticated patient."""
    pid = current_user["user_id"]
    rows = execute_query(
        """
        SELECT a.assignment_id, a.doctor_id, a.assignment_status, a.consent_status,
               a.consent_given_at, a.consent_revoked_at, a.created_at,
               u.name AS doctor_name, u.email AS doctor_email,
               d.qualification, d.specialization, d.registration_authority,
               d.experience_years, d.clinic_address, d.verification_status
        FROM doctor_patient_assignments a
        JOIN doctor_profiles d ON a.doctor_id = d.doctor_id
        JOIN users u ON d.user_id = u.user_id
        WHERE a.patient_id = %s
        ORDER BY a.created_at DESC
        """,
        (pid,),
    )
    for r in rows:
        for k in ("consent_given_at", "consent_revoked_at", "created_at"):
            r[k] = r[k].strftime("%Y-%m-%d %H:%M:%S") if r.get(k) else ""
    return rows


@router.post("/doctor-requests/{request_id}/approve")
async def approve_doctor_request(
    request_id: int,
    current_user: Dict[str, Any] = Depends(require_roles("patient")),
) -> Dict[str, Any]:
    pid = current_user["user_id"]
    rows = execute_query(
        "SELECT assignment_id FROM doctor_patient_assignments WHERE assignment_id = %s AND patient_id = %s",
        (request_id, pid),
    )
    if not rows:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Doctor request not found.")
    execute_update(
        """
        UPDATE doctor_patient_assignments
        SET assignment_status = 'approved',
            consent_status = 'approved',
            consent_given_at = NOW(),
            consent_revoked_at = NULL
        WHERE assignment_id = %s AND patient_id = %s
        """,
        (request_id, pid),
    )
    log_audit_event(pid, "patient", "consent_approved", "doctor_patient_assignments", request_id, "success")
    return {"assignment_id": request_id, "status": "approved", "message": "Doctor access and consent approved."}


@router.post("/doctor-requests/{request_id}/reject")
async def reject_doctor_request(
    request_id: int,
    current_user: Dict[str, Any] = Depends(require_roles("patient")),
) -> Dict[str, Any]:
    pid = current_user["user_id"]
    rows = execute_query(
        "SELECT assignment_id FROM doctor_patient_assignments WHERE assignment_id = %s AND patient_id = %s",
        (request_id, pid),
    )
    if not rows:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Doctor request not found.")
    execute_update(
        """
        UPDATE doctor_patient_assignments
        SET assignment_status = 'rejected',
            consent_status = 'rejected'
        WHERE assignment_id = %s AND patient_id = %s
        """,
        (request_id, pid),
    )
    log_audit_event(pid, "patient", "consent_rejected", "doctor_patient_assignments", request_id, "success")
    return {"assignment_id": request_id, "status": "rejected", "message": "Doctor request rejected."}


@router.post("/consent/{assignment_id}/revoke")
async def revoke_doctor_consent(
    assignment_id: int,
    current_user: Dict[str, Any] = Depends(require_roles("patient")),
) -> Dict[str, Any]:
    pid = current_user["user_id"]
    rows = execute_query(
        "SELECT assignment_id FROM doctor_patient_assignments WHERE assignment_id = %s AND patient_id = %s",
        (assignment_id, pid),
    )
    if not rows:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found.")
    execute_update(
        """
        UPDATE doctor_patient_assignments
        SET assignment_status = 'revoked',
            consent_status = 'revoked',
            consent_revoked_at = NOW()
        WHERE assignment_id = %s AND patient_id = %s
        """,
        (assignment_id, pid),
    )
    log_audit_event(pid, "patient", "consent_revoked", "doctor_patient_assignments", assignment_id, "success")
    return {"assignment_id": assignment_id, "status": "revoked", "message": "Doctor consent revoked immediately."}


@router.get("/consultations")
async def get_my_consultations(current_user: Dict[str, Any] = Depends(require_roles("patient"))) -> List[Dict[str, Any]]:
    """Retrieve doctor-authored consultation notes for the authenticated patient."""
    pid = current_user["user_id"]
    rows = execute_query(
        """
        SELECT c.note_id, c.doctor_id, c.consultation_date, c.symptoms_recorded,
               c.clinical_observations, c.doctor_notes, c.follow_up_recommendation,
               u.name AS doctor_name, d.specialization
        FROM consultation_notes c
        JOIN doctor_profiles d ON c.doctor_id = d.doctor_id
        JOIN users u ON d.user_id = u.user_id
        WHERE c.patient_id = %s
        ORDER BY c.consultation_date DESC
        """,
        (pid,),
    )
    for r in rows:
        r["consultation_date"] = r["consultation_date"].strftime("%Y-%m-%d %H:%M:%S") if r.get("consultation_date") else ""
    return rows
