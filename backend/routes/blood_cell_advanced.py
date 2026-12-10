"""
Authenticated FastAPI Routes for Task 19: Advanced Blood Cell Classification
(Custom CNN, ResNet18, EfficientNet-B0) and Grad-CAM Explainability.
"""

import base64
from typing import Any, Dict, Literal, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from backend.services.blood_cell_gradcam_service import generate_blood_cell_gradcam
from backend.services.blood_cell_model_comparison_service import (
    get_advanced_model_info,
    get_blood_cell_comparison_report,
    list_advanced_blood_cell_models,
    predict_blood_cell_with_model,
)
from backend.services.experimental_models_service import predict_experimental_blood_cell_6class
from backend.services.rbac_service import get_current_user

router = APIRouter()


class AdvancedBloodCellPredictRequest(BaseModel):
    user_id: int = Field(..., gt=0)
    model_id: Literal["mlp_baseline", "custom_cnn", "resnet18", "efficientnet_b0"] = "resnet18"
    filename: str = Field(..., min_length=3, max_length=255)
    image_base64: str = Field(..., min_length=8)


class AdvancedBloodCellGradCAMRequest(BaseModel):
    user_id: int = Field(..., gt=0)
    model_id: Literal["mlp_baseline", "custom_cnn", "resnet18", "efficientnet_b0"] = "resnet18"
    filename: str = Field(..., min_length=3, max_length=255)
    image_base64: str = Field(..., min_length=8)
    target_class_idx: Optional[int] = Field(None, ge=0, le=7)


def _decode_image_b64(b64_str: str) -> bytes:
    try:
        return base64.b64decode(b64_str, validate=True)
    except Exception:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid base64 image payload.")


@router.get("/models")
async def get_models(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    return {"models": list_advanced_blood_cell_models()}


@router.get("/model-info/{model_id}")
async def get_model_info(model_id: str, current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    try:
        return get_advanced_model_info(model_id)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(fnf))


@router.get("/comparison")
async def get_comparison(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    try:
        return get_blood_cell_comparison_report()
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(fnf))


@router.post("/predict")
async def predict_advanced(
    payload: AdvancedBloodCellPredictRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    if int(current_user["user_id"]) != int(payload.user_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cross-user prediction request is forbidden.")
    raw = _decode_image_b64(payload.image_base64)
    try:
        return predict_blood_cell_with_model(payload.model_id, payload.filename, raw)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(fnf))


@router.post("/gradcam")
async def gradcam_advanced(
    payload: AdvancedBloodCellGradCAMRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    if int(current_user["user_id"]) != int(payload.user_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cross-user Grad-CAM request is forbidden.")
    raw = _decode_image_b64(payload.image_base64)
    try:
        return generate_blood_cell_gradcam(
            model_id=payload.model_id,
            filename=payload.filename,
            raw_bytes=raw,
            target_class_idx=payload.target_class_idx,
        )
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(fnf))


class Experimental6ClassBloodCellRequest(BaseModel):
    user_id: int = Field(..., gt=0)
    filename: str = Field(..., min_length=3, max_length=255)
    image_base64: str = Field(..., min_length=8)


@router.post("/experimental-6class/predict")
async def predict_experimental_6class(
    payload: Experimental6ClassBloodCellRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Run isolated 6-class experimental blood cell inference (excludes 'ig' and 'neutrophil')."""
    if int(current_user["user_id"]) != int(payload.user_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cross-user prediction request is forbidden.")
    raw = _decode_image_b64(payload.image_base64)
    try:
        return predict_experimental_blood_cell_6class(payload.filename, raw)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(fnf))
