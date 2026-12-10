"""
Health Information Routes Module

This file handles health information endpoints:
- Saving health information for a user
- Retrieving health information for a user

How it works:
1. Health data is validated using Pydantic models
2. Symptoms list is converted to comma-separated string for storage
3. Data is stored in the health_records table in MySQL
4. Stored data can be retrieved later for display on dashboard
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import Any, Dict, List
from backend.database import execute_query, execute_update
from backend.models import HealthRecord, HealthRecordResponse
from backend.services.rbac_service import authorize_patient_clinical_access, get_current_user, require_roles

# Create router for health endpoints
router = APIRouter()


@router.post("/save", status_code=status.HTTP_201_CREATED)
async def save_health_info(
    health: HealthRecord,
    current_user: Dict[str, Any] = Depends(require_roles("patient")),
):
    """
    Save health information for the authenticated patient.
    """
    if health.user_id != current_user["user_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: cannot save health records for another user.",
        )
    # Convert symptoms list to comma-separated string for storage
    symptoms_str = ",".join(health.symptoms)

    insert_query = """
    INSERT INTO health_records (
        user_id, age, gender, symptoms, duration, severity,
        medical_history, current_medications, smoking, alcohol,
        exercise, diet, created_at
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
    """

    rows_affected = execute_update(
        insert_query,
        (
            health.user_id,
            health.age,
            health.gender,
            symptoms_str,
            health.duration,
            health.severity,
            health.medical_history or "",
            health.current_medications or "",
            health.smoking or "",
            health.alcohol or "",
            health.exercise or "",
            health.diet or ""
        )
    )

    if rows_affected > 0:
        return {"message": "Health information saved successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save health information"
        )


@router.get("/records/{user_id}", response_model=List[HealthRecordResponse])
async def get_health_records(
    user_id: int,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """
    Fetch health records for a user (requires Bearer auth + patient ownership or consented approved doctor).
    """
    authorize_patient_clinical_access(current_user, user_id, "health_records")
    query = """
    SELECT record_id, user_id, age, gender, symptoms, duration, severity,
           medical_history, current_medications, smoking, alcohol,
           exercise, diet, created_at
    FROM health_records
    WHERE user_id = %s
    ORDER BY created_at DESC
    """

    records = execute_query(query, (user_id,))

    # Convert symptoms string back to list and format timestamps for frontend
    for record in records:
        if record.get("symptoms"):
            record["symptoms"] = [s.strip() for s in record["symptoms"].split(",") if s.strip()]
        else:
            record["symptoms"] = []
        if record.get("created_at"):
            record["created_at"] = record["created_at"].strftime("%Y-%m-%d %H:%M:%S")
        else:
            record["created_at"] = ""
        for key in ["medical_history", "current_medications", "smoking", "alcohol", "exercise", "diet"]:
            if record.get(key) is None:
                record[key] = ""

    return records
