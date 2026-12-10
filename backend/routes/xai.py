"""
Authenticated FastAPI Routes for Explainable AI (XAI) using SHAP and LIME.
Enforces JWT authentication, patient ownership, doctor-patient consent, and strict model validation.
"""

from typing import Any, Dict, Literal, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
import lime
import shap

from backend.services.rbac_service import get_current_user
from backend.services.xai_service import (
    fetch_global_importance,
    generate_xai_explanation,
    list_xai_supported_models,
)

router = APIRouter()


class XAIExplainRequest(BaseModel):
    model_id: str = Field(..., min_length=2, max_length=64, pattern=r"^[a-zA-Z0-9_]+$")
    features: Optional[Dict[str, Any]] = None
    prediction_id: Optional[int] = Field(None, gt=0)
    explanation_method: Literal["shap", "lime", "both"] = "both"
    requested_class: int = Field(default=1, ge=0, le=1)


@router.get("/health")
async def xai_health() -> Dict[str, Any]:
    """Return XAI service and SHAP/LIME library readiness."""
    return {
        "status": "healthy",
        "shap_version": getattr(shap, "__version__", "unknown"),
        "lime_available": lime is not None,
    }


@router.get("/supported-models")
async def get_supported_models(
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """List all production models and their SHAP/LIME compatibility status."""
    return {"models": list_xai_supported_models()}


@router.get("/feature-importance/{model_id}")
async def get_feature_importance(
    model_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Return global mean(|SHAP|) feature importance for a supported model."""
    if not model_id.replace("_", "").isalnum():
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid model_id format.")
    try:
        return fetch_global_importance(model_id)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(fnf))
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to compute global feature importance.",
        )


@router.post("/explain")
async def explain_prediction(
    payload: XAIExplainRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Generate local SHAP and/or LIME explanations and a patient-friendly summary."""
    try:
        return generate_xai_explanation(
            model_id=payload.model_id,
            current_user=current_user,
            features=payload.features,
            prediction_id=payload.prediction_id,
            explanation_method=payload.explanation_method,
            requested_class=payload.requested_class,
        )
    except PermissionError as pe:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(pe))
    except HTTPException:
        raise
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(fnf))
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate XAI explanation.",
        )
