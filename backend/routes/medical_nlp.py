"""
Authenticated FastAPI Routes for Medical NLP & Intelligent Symptom Extraction.
Does not log raw sensitive health descriptions, does not auto-save to DB,
and does not transmit patient text to external APIs.
"""

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field, StrictStr

from backend.services.medical_nlp_service import (
    analyze_medical_text,
    list_supported_symptom_vocabulary,
)
from backend.services.medical_text_preprocessing import MAX_INPUT_LENGTH
from backend.services.rbac_service import get_current_user

router = APIRouter()


class MedicalNLPExtractRequest(BaseModel):
    text: StrictStr = Field(..., min_length=1, max_length=MAX_INPUT_LENGTH)
    user_id: Optional[int] = Field(None, gt=0)


@router.get("/health")
async def medical_nlp_health() -> Dict[str, Any]:
    """Return offline Medical NLP service status."""
    return {
        "status": "healthy",
        "mode": "offline_rule_based_nlp",
        "external_api_required": False,
        "max_input_length": MAX_INPUT_LENGTH,
    }


@router.get("/symptom-vocabulary")
async def get_symptom_vocabulary() -> Dict[str, Any]:
    """Return the documented symptom vocabulary and synonym mappings."""
    return list_supported_symptom_vocabulary()


@router.post("/extract")
async def extract_symptoms(
    payload: MedicalNLPExtractRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Extract structured symptoms, negation/uncertainty, duration, severity, frequency, and locations."""
    auth_uid = int(current_user["user_id"])
    if payload.user_id is not None and int(payload.user_id) != auth_uid:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cross-user medical NLP extraction is forbidden.",
        )
    try:
        return analyze_medical_text(payload.text)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to analyze health description.",
        )
