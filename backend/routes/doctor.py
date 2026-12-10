"""
FastAPI Doctor Portal Routes.
"""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, EmailStr, Field, field_validator

from backend.services.doctor_service import (
    create_assignment_request,
    create_consultation_note,
    get_consented_patient_records,
    get_doctor_dashboard_stats,
    get_doctor_profile_by_user,
    list_consented_patients,
    list_consultations_for_doctor,
    list_doctor_assignments,
    register_doctor_account,
    update_consultation_note,
    update_doctor_profile_by_user,
)
from backend.services.rbac_service import require_approved_doctor, require_roles

router = APIRouter()


class DoctorRegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    qualification: str = Field(..., min_length=2, max_length=150)
    specialization: str = Field(..., min_length=2, max_length=150)
    registration_number: str = Field(..., min_length=3, max_length=100)
    registration_authority: str = Field(..., min_length=2, max_length=150)
    experience_years: int = Field(..., ge=0, le=70)
    clinic_address: str = Field(..., min_length=3, max_length=500)
    contact_number: str = Field(..., min_length=5, max_length=30)

    @field_validator("email", mode="before")
    @classmethod
    def _norm_email(cls, v: Any) -> Any:
        return v.strip().lower() if isinstance(v, str) else v


class DoctorProfileUpdateRequest(BaseModel):
    qualification: Optional[str] = Field(None, min_length=2, max_length=150)
    specialization: Optional[str] = Field(None, min_length=2, max_length=150)
    experience_years: Optional[int] = Field(None, ge=0, le=70)
    clinic_address: Optional[str] = Field(None, min_length=3, max_length=500)
    contact_number: Optional[str] = Field(None, min_length=5, max_length=30)


class AssignmentRequestBody(BaseModel):
    patient_email: EmailStr

    @field_validator("patient_email", mode="before")
    @classmethod
    def _norm_email(cls, v: Any) -> Any:
        return v.strip().lower() if isinstance(v, str) else v


class ConsultationCreateRequest(BaseModel):
    patient_id: int = Field(..., gt=0)
    symptoms_recorded: Optional[str] = ""
    clinical_observations: str = Field(..., min_length=2)
    doctor_notes: str = Field(..., min_length=2)
    follow_up_recommendation: Optional[str] = ""


class ConsultationUpdateRequest(BaseModel):
    clinical_observations: str = Field(..., min_length=2)
    doctor_notes: str = Field(..., min_length=2)
    follow_up_recommendation: Optional[str] = ""


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register_doctor(payload: DoctorRegisterRequest) -> Dict[str, Any]:
    """Register a doctor account in 'pending' verification status (requires admin approval)."""
    try:
        return register_doctor_account(
            name=payload.name,
            email=payload.email,
            password=payload.password,
            qualification=payload.qualification,
            specialization=payload.specialization,
            registration_number=payload.registration_number,
            registration_authority=payload.registration_authority,
            experience_years=payload.experience_years,
            clinic_address=payload.clinic_address,
            contact_number=payload.contact_number,
        )
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))


@router.get("/verification-status")
async def verification_status(current_user: Dict[str, Any] = Depends(require_roles("doctor"))) -> Dict[str, Any]:
    prof = get_doctor_profile_by_user(current_user["user_id"])
    if not prof:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Doctor profile not found.")
    return {
        "doctor_id": prof["doctor_id"],
        "verification_status": prof["verification_status"],
        "decision_reason": prof.get("decision_reason") or "",
    }


@router.get("/profile")
async def get_profile(current_user: Dict[str, Any] = Depends(require_roles("doctor"))) -> Dict[str, Any]:
    prof = get_doctor_profile_by_user(current_user["user_id"])
    if not prof:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Doctor profile not found.")
    return prof


@router.put("/profile")
async def update_profile(
    payload: DoctorProfileUpdateRequest,
    current_user: Dict[str, Any] = Depends(require_roles("doctor")),
) -> Dict[str, Any]:
    return update_doctor_profile_by_user(
        user_id=current_user["user_id"],
        qualification=payload.qualification,
        specialization=payload.specialization,
        experience_years=payload.experience_years,
        clinic_address=payload.clinic_address,
        contact_number=payload.contact_number,
    )


@router.get("/dashboard")
async def doctor_dashboard(current_user: Dict[str, Any] = Depends(require_roles("doctor"))) -> Dict[str, Any]:
    return get_doctor_dashboard_stats(current_user["user_id"])


@router.get("/patients")
async def get_assigned_patients(current_user: Dict[str, Any] = Depends(require_approved_doctor)) -> List[Dict[str, Any]]:
    doc = current_user["doctor_profile"]
    return list_consented_patients(doc["doctor_id"])


@router.get("/patients/{patient_id}/records")
async def get_patient_records(
    patient_id: int,
    current_user: Dict[str, Any] = Depends(require_approved_doctor),
) -> Dict[str, Any]:
    doc = current_user["doctor_profile"]
    try:
        return get_consented_patient_records(doc["doctor_id"], current_user["user_id"], patient_id)
    except PermissionError as pe:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(pe))
    except LookupError as le:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(le))


@router.post("/assignments", status_code=status.HTTP_201_CREATED)
async def request_assignment(
    payload: AssignmentRequestBody,
    current_user: Dict[str, Any] = Depends(require_approved_doctor),
) -> Dict[str, Any]:
    doc = current_user["doctor_profile"]
    try:
        return create_assignment_request(doc["doctor_id"], current_user["user_id"], payload.patient_email)
    except LookupError as le:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(le))
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))


@router.get("/assignments")
async def get_assignments(current_user: Dict[str, Any] = Depends(require_approved_doctor)) -> List[Dict[str, Any]]:
    doc = current_user["doctor_profile"]
    return list_doctor_assignments(doc["doctor_id"])


@router.post("/consultations", status_code=status.HTTP_201_CREATED)
async def add_consultation(
    payload: ConsultationCreateRequest,
    current_user: Dict[str, Any] = Depends(require_approved_doctor),
) -> Dict[str, Any]:
    doc = current_user["doctor_profile"]
    try:
        nid = create_consultation_note(
            doctor_id=doc["doctor_id"],
            doctor_user_id=current_user["user_id"],
            patient_id=payload.patient_id,
            symptoms_recorded=payload.symptoms_recorded or "",
            clinical_observations=payload.clinical_observations,
            doctor_notes=payload.doctor_notes,
            follow_up_recommendation=payload.follow_up_recommendation or "",
        )
        return {"note_id": nid, "message": "Consultation note saved."}
    except PermissionError as pe:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(pe))


@router.put("/consultations/{note_id}")
async def edit_consultation(
    note_id: int,
    payload: ConsultationUpdateRequest,
    current_user: Dict[str, Any] = Depends(require_approved_doctor),
) -> Dict[str, Any]:
    doc = current_user["doctor_profile"]
    try:
        update_consultation_note(
            doctor_id=doc["doctor_id"],
            doctor_user_id=current_user["user_id"],
            note_id=note_id,
            clinical_observations=payload.clinical_observations,
            doctor_notes=payload.doctor_notes,
            follow_up_recommendation=payload.follow_up_recommendation or "",
        )
        return {"note_id": note_id, "message": "Consultation note updated."}
    except LookupError as le:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(le))
    except PermissionError as pe:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(pe))


@router.get("/consultations")
async def get_consultations(
    patient_id: Optional[int] = Query(None, gt=0),
    current_user: Dict[str, Any] = Depends(require_approved_doctor),
) -> List[Dict[str, Any]]:
    doc = current_user["doctor_profile"]
    return list_consultations_for_doctor(doc["doctor_id"], patient_id=patient_id)
