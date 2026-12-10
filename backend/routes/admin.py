"""
FastAPI Admin Portal Routes.
Strictly enforces role='admin' via Depends(require_roles("admin")) on every endpoint.
"""

import json
import os
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from backend.database import execute_query, execute_update
from backend.services.audit_service import log_audit_event
from backend.services.rag_service import reload_vectorstore
from backend.services.rbac_service import require_roles
from scripts.ingest_chatbot_knowledge import KNOWLEDGE_DIR, METADATA_PATH, ingest_knowledge

router = APIRouter()


class UserStatusPatch(BaseModel):
    is_active: bool


class DoctorDecisionRequest(BaseModel):
    reason: Optional[str] = Field("", max_length=255)


class AdminHospitalCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    address: str = Field(..., min_length=3)
    area: Optional[str] = ""
    city: str = Field(..., min_length=2, max_length=100)
    state: Optional[str] = ""
    pin_code: Optional[str] = ""
    contact: Optional[str] = ""
    email: Optional[str] = ""
    website: Optional[str] = ""
    specialties: str = Field(..., min_length=2)
    hospital_type: Optional[str] = ""
    emergency_services: bool = False
    is_demo: bool = False
    verification_status: str = Field("unverified", pattern="^(verified|unverified|demo_unverified)$")
    source_name: Optional[str] = ""
    source_url: Optional[str] = ""
    latitude: Optional[float] = Field(None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(None, ge=-180.0, le=180.0)


class AdminHospitalUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    specialties: Optional[str] = None
    emergency_services: Optional[bool] = None
    verification_status: Optional[str] = Field(None, pattern="^(verified|unverified|demo_unverified)$")
    source_name: Optional[str] = None
    source_url: Optional[str] = None
    is_active: Optional[bool] = None


class ChatbotDocCreate(BaseModel):
    doc_id: str = Field(..., min_length=2, max_length=80, pattern="^[a-zA-Z0-9_-]+$")
    title: str = Field(..., min_length=3, max_length=200)
    organization: str = Field(..., min_length=2, max_length=150)
    source_url: str = Field(..., min_length=8, max_length=300)
    topic: str = Field("general", max_length=64)
    retrieved_date: str = Field("2026-11-25", max_length=20)
    content: str = Field(..., min_length=20)


class MlGovernanceDecision(BaseModel):
    decision: str = Field(..., pattern="^(approved_candidate|rejected|needs_review)$")
    review_notes: Optional[str] = Field("", max_length=500)


@router.get("/dashboard")
async def admin_dashboard(admin_user: Dict[str, Any] = Depends(require_roles("admin"))) -> Dict[str, Any]:
    total_users = execute_query("SELECT COUNT(*) AS c FROM users")[0]["c"]
    total_patients = execute_query("SELECT COUNT(*) AS c FROM users WHERE role = 'patient'")[0]["c"]
    total_doctors = execute_query("SELECT COUNT(*) AS c FROM users WHERE role = 'doctor'")[0]["c"]
    pending_docs = execute_query("SELECT COUNT(*) AS c FROM doctor_profiles WHERE verification_status = 'pending'")[0]["c"]
    approved_docs = execute_query("SELECT COUNT(*) AS c FROM doctor_profiles WHERE verification_status = 'approved'")[0]["c"]
    suspended_docs = execute_query("SELECT COUNT(*) AS c FROM doctor_profiles WHERE verification_status = 'suspended'")[0]["c"]
    active_assign = execute_query(
        "SELECT COUNT(*) AS c FROM doctor_patient_assignments WHERE assignment_status = 'approved' AND consent_status = 'approved'"
    )[0]["c"]
    total_hosp = execute_query("SELECT COUNT(*) AS c FROM hospitals WHERE is_active = 1")[0]["c"]
    demo_hosp = execute_query("SELECT COUNT(*) AS c FROM hospitals WHERE is_active = 1 AND is_demo = 1")[0]["c"]
    verif_hosp = execute_query("SELECT COUNT(*) AS c FROM hospitals WHERE is_active = 1 AND verification_status = 'verified'")[0]["c"]
    recent_audit = execute_query(
        "SELECT audit_id, actor_user_id, actor_role, action, resource_type, resource_id, outcome, timestamp FROM audit_logs ORDER BY audit_id DESC LIMIT 10"
    )
    for ev in recent_audit:
        ev["timestamp"] = ev["timestamp"].strftime("%Y-%m-%d %H:%M:%S") if ev.get("timestamp") else ""
    return {
        "total_users": int(total_users),
        "total_patients": int(total_patients),
        "total_doctors": int(total_doctors),
        "pending_doctor_approvals": int(pending_docs),
        "approved_doctors": int(approved_docs),
        "suspended_doctors": int(suspended_docs),
        "active_assignments": int(active_assign),
        "total_hospitals": int(total_hosp),
        "demo_hospitals": int(demo_hosp),
        "verified_hospitals": int(verif_hosp),
        "recent_audit_events": recent_audit,
    }


@router.get("/users")
async def list_users(
    search: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    admin_user: Dict[str, Any] = Depends(require_roles("admin")),
) -> List[Dict[str, Any]]:
    conds = []
    params: List[Any] = []
    if search and search.strip():
        conds.append("(LOWER(name) LIKE %s OR LOWER(email) LIKE %s)")
        s = f"%{search.strip().lower()}%"
        params.extend([s, s])
    if role and role != "all":
        conds.append("role = %s")
        params.append(role)
    where_sql = f"WHERE {' AND '.join(conds)}" if conds else ""
    rows = execute_query(
        f"SELECT user_id, name, email, role, is_active, created_at FROM users {where_sql} ORDER BY user_id DESC LIMIT 200",
        tuple(params) if params else None,
    )
    for r in rows:
        r["is_active"] = bool(r.get("is_active", 1))
        r["created_at"] = r["created_at"].strftime("%Y-%m-%d %H:%M:%S") if r.get("created_at") else ""
    return rows


@router.patch("/users/{user_id}/status")
async def toggle_user_status(
    user_id: int,
    payload: UserStatusPatch,
    admin_user: Dict[str, Any] = Depends(require_roles("admin")),
) -> Dict[str, Any]:
    if user_id == admin_user["user_id"] and not payload.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Administrators cannot deactivate their own account.")
    rows = execute_query("SELECT user_id FROM users WHERE user_id = %s", (user_id,))
    if not rows:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    execute_update("UPDATE users SET is_active = %s WHERE user_id = %s", (1 if payload.is_active else 0, user_id))
    log_audit_event(
        admin_user["user_id"],
        "admin",
        "admin_user_status_change",
        "users",
        user_id,
        "success",
        {"is_active": payload.is_active},
    )
    return {"user_id": user_id, "is_active": payload.is_active}


@router.get("/doctors/pending")
async def get_pending_doctors(admin_user: Dict[str, Any] = Depends(require_roles("admin"))) -> List[Dict[str, Any]]:
    rows = execute_query(
        """
        SELECT d.*, u.name, u.email, u.is_active
        FROM doctor_profiles d
        JOIN users u ON d.user_id = u.user_id
        ORDER BY (d.verification_status = 'pending') DESC, d.created_at DESC
        """
    )
    for r in rows:
        for k in ("approved_at", "created_at", "updated_at"):
            r[k] = r[k].strftime("%Y-%m-%d %H:%M:%S") if r.get(k) else ""
        r["is_active"] = bool(r.get("is_active", 1))
    return rows


def _set_doctor_status(doctor_id: int, new_status: str, reason: str, admin_id: int) -> Dict[str, Any]:
    rows = execute_query("SELECT doctor_id, user_id FROM doctor_profiles WHERE doctor_id = %s", (doctor_id,))
    if not rows:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Doctor profile not found.")
    execute_update(
        """
        UPDATE doctor_profiles
        SET verification_status = %s,
            decision_reason = %s,
            approved_by = %s,
            approved_at = NOW()
        WHERE doctor_id = %s
        """,
        (new_status, reason.strip(), admin_id, doctor_id),
    )
    log_audit_event(
        admin_id,
        "admin",
        f"doctor_{new_status}",
        "doctor_profiles",
        doctor_id,
        "success",
        {"reason": reason},
    )
    return {"doctor_id": doctor_id, "verification_status": new_status}


@router.post("/doctors/{doctor_id}/approve")
async def approve_doctor(
    doctor_id: int,
    payload: DoctorDecisionRequest = DoctorDecisionRequest(),
    admin_user: Dict[str, Any] = Depends(require_roles("admin")),
) -> Dict[str, Any]:
    return _set_doctor_status(doctor_id, "approved", payload.reason or "Approved by administrator", admin_user["user_id"])


@router.post("/doctors/{doctor_id}/reject")
async def reject_doctor(
    doctor_id: int,
    payload: DoctorDecisionRequest = DoctorDecisionRequest(),
    admin_user: Dict[str, Any] = Depends(require_roles("admin")),
) -> Dict[str, Any]:
    return _set_doctor_status(doctor_id, "rejected", payload.reason or "Rejected by administrator", admin_user["user_id"])


@router.post("/doctors/{doctor_id}/suspend")
async def suspend_doctor(
    doctor_id: int,
    payload: DoctorDecisionRequest = DoctorDecisionRequest(),
    admin_user: Dict[str, Any] = Depends(require_roles("admin")),
) -> Dict[str, Any]:
    return _set_doctor_status(doctor_id, "suspended", payload.reason or "Suspended by administrator", admin_user["user_id"])


@router.post("/hospitals", status_code=status.HTTP_201_CREATED)
async def admin_add_hospital(
    payload: AdminHospitalCreate,
    admin_user: Dict[str, Any] = Depends(require_roles("admin")),
) -> Dict[str, Any]:
    verif = "demo_unverified" if payload.is_demo else payload.verification_status
    execute_update(
        """
        INSERT INTO hospitals (
            name, address, area, city, state, pin_code, contact, email, website,
            specialties, hospital_type, emergency_services, is_active, is_demo,
            verification_status, source_name, source_url, latitude, longitude
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 1, %s, %s, %s, %s, %s, %s)
        """,
        (
            payload.name.strip(),
            payload.address.strip(),
            (payload.area or "").strip(),
            payload.city.strip(),
            (payload.state or "").strip(),
            (payload.pin_code or "").strip(),
            (payload.contact or "").strip(),
            (payload.email or "").strip(),
            (payload.website or "").strip(),
            payload.specialties.strip(),
            (payload.hospital_type or "").strip(),
            1 if payload.emergency_services else 0,
            1 if payload.is_demo else 0,
            verif,
            (payload.source_name or "").strip(),
            (payload.source_url or "").strip(),
            payload.latitude,
            payload.longitude,
        ),
    )
    hid = int(execute_query("SELECT hospital_id FROM hospitals ORDER BY hospital_id DESC LIMIT 1")[0]["hospital_id"])
    log_audit_event(admin_user["user_id"], "admin", "hospital_created", "hospitals", hid, "success")
    return {"hospital_id": hid, "message": "Hospital added."}


@router.put("/hospitals/{hospital_id}")
async def admin_update_hospital(
    hospital_id: int,
    payload: AdminHospitalUpdate,
    admin_user: Dict[str, Any] = Depends(require_roles("admin")),
) -> Dict[str, Any]:
    rows = execute_query("SELECT * FROM hospitals WHERE hospital_id = %s", (hospital_id,))
    if not rows:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hospital not found.")
    h = rows[0]
    if bool(h.get("is_demo")) and payload.verification_status == "verified":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Demo hospitals cannot be marked as verified.")
    execute_update(
        """
        UPDATE hospitals
        SET name = %s, address = %s, city = %s, specialties = %s,
            emergency_services = %s, verification_status = %s,
            source_name = %s, source_url = %s, is_active = %s
        WHERE hospital_id = %s
        """,
        (
            (payload.name or h["name"]).strip(),
            (payload.address or h["address"]).strip(),
            (payload.city or h["city"]).strip(),
            (payload.specialties or h["specialties"] or "").strip(),
            (1 if payload.emergency_services else 0) if payload.emergency_services is not None else h["emergency_services"],
            payload.verification_status or h["verification_status"],
            payload.source_name if payload.source_name is not None else (h.get("source_name") or ""),
            payload.source_url if payload.source_url is not None else (h.get("source_url") or ""),
            (1 if payload.is_active else 0) if payload.is_active is not None else h["is_active"],
            hospital_id,
        ),
    )
    log_audit_event(admin_user["user_id"], "admin", "hospital_updated", "hospitals", hospital_id, "success")
    return {"hospital_id": hospital_id, "message": "Hospital updated."}


@router.get("/chatbot/documents")
async def admin_list_kb_docs(admin_user: Dict[str, Any] = Depends(require_roles("admin"))) -> List[Dict[str, Any]]:
    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


@router.post("/chatbot/documents", status_code=status.HTTP_201_CREATED)
async def admin_add_kb_doc(
    payload: ChatbotDocCreate,
    admin_user: Dict[str, Any] = Depends(require_roles("admin")),
) -> Dict[str, Any]:
    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        docs = json.load(f)
    docs = [d for d in docs if d["doc_id"] != payload.doc_id]
    rel_name = f"docs/{payload.doc_id}.md"
    docs.append(
        {
            "doc_id": payload.doc_id,
            "filename": rel_name,
            "title": payload.title,
            "organization": payload.organization,
            "source_url": payload.source_url,
            "topic": payload.topic,
            "retrieved_date": payload.retrieved_date,
        }
    )
    doc_path = os.path.join(KNOWLEDGE_DIR, rel_name)
    os.makedirs(os.path.dirname(doc_path), exist_ok=True)
    with open(doc_path, "w", encoding="utf-8") as df:
        df.write(payload.content.strip() + "\n")
    with open(METADATA_PATH, "w", encoding="utf-8") as mf:
        json.dump(docs, mf, indent=2)
    log_audit_event(admin_user["user_id"], "admin", "kb_document_upserted", "chatbot_knowledge", payload.doc_id, "success")
    return {"doc_id": payload.doc_id, "message": "Trusted document saved. Trigger re-ingestion to index."}


@router.delete("/chatbot/documents/{doc_id}")
async def admin_delete_kb_doc(
    doc_id: str,
    admin_user: Dict[str, Any] = Depends(require_roles("admin")),
) -> Dict[str, Any]:
    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        docs = json.load(f)
    new_docs = [d for d in docs if d["doc_id"] != doc_id]
    if len(new_docs) == len(docs):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    with open(METADATA_PATH, "w", encoding="utf-8") as mf:
        json.dump(new_docs, mf, indent=2)
    log_audit_event(admin_user["user_id"], "admin", "kb_document_removed", "chatbot_knowledge", doc_id, "success")
    return {"doc_id": doc_id, "message": "Document removed from metadata. Trigger re-ingestion to update index."}


@router.post("/chatbot/reingest")
async def admin_reingest_kb(admin_user: Dict[str, Any] = Depends(require_roles("admin"))) -> Dict[str, Any]:
    res = ingest_knowledge(force=True)
    reload_vectorstore()
    log_audit_event(admin_user["user_id"], "admin", "kb_reingested", "chatbot_vectorstore", "faiss", "success")
    return res


@router.get("/ml-governance/experiments")
async def admin_list_experiments(admin_user: Dict[str, Any] = Depends(require_roles("admin"))) -> List[Dict[str, Any]]:
    rows = execute_query(
        """
        SELECT e.experiment_id, e.user_id, e.dataset_name, e.algorithm_name,
               e.experiment_status, e.metrics_json, e.created_at,
               g.decision, g.review_notes, g.created_at AS reviewed_at
        FROM ml_experiments e
        LEFT JOIN ml_governance_decisions g ON e.experiment_id = g.experiment_id
        ORDER BY e.created_at DESC LIMIT 100
        """
    )
    for r in rows:
        r["created_at"] = r["created_at"].strftime("%Y-%m-%d %H:%M:%S") if r.get("created_at") else ""
        r["reviewed_at"] = r["reviewed_at"].strftime("%Y-%m-%d %H:%M:%S") if r.get("reviewed_at") else ""
        r["metrics"] = json.loads(r.pop("metrics_json", "{}") or "{}")
    return rows


@router.post("/ml-governance/{experiment_id}/decision")
async def admin_ml_governance_decision(
    experiment_id: str,
    payload: MlGovernanceDecision,
    admin_user: Dict[str, Any] = Depends(require_roles("admin")),
) -> Dict[str, Any]:
    rows = execute_query("SELECT experiment_id FROM ml_experiments WHERE experiment_id = %s", (experiment_id,))
    if not rows:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Experiment not found.")
    execute_update(
        """
        INSERT INTO ml_governance_decisions (experiment_id, reviewed_by, decision, review_notes)
        VALUES (%s, %s, %s, %s)
        """,
        (experiment_id, admin_user["user_id"], payload.decision, (payload.review_notes or "").strip()),
    )
    log_audit_event(
        admin_user["user_id"],
        "admin",
        f"ml_governance_{payload.decision}",
        "ml_experiments",
        experiment_id,
        "success",
    )
    return {"experiment_id": experiment_id, "decision": payload.decision}


@router.get("/audit-logs")
async def admin_get_audit_logs(
    limit: int = Query(100, ge=1, le=500),
    admin_user: Dict[str, Any] = Depends(require_roles("admin")),
) -> List[Dict[str, Any]]:
    rows = execute_query(
        """
        SELECT audit_id, actor_user_id, actor_role, action, resource_type,
               resource_id, timestamp, outcome, metadata
        FROM audit_logs
        ORDER BY audit_id DESC
        LIMIT %s
        """,
        (int(limit),),
    )
    for r in rows:
        r["timestamp"] = r["timestamp"].strftime("%Y-%m-%d %H:%M:%S") if r.get("timestamp") else ""
    return rows
