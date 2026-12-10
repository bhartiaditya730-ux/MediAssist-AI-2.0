"""
Disease Prediction Routes Module

This file handles disease prediction endpoints:
- Validates that user exists before accepting prediction request
- Performs strict feature presence and range checking
- Emits prediction via trained scikit-learn pipelines
- Persists prediction records to MySQL prediction_history table
- Reports availability status of all models
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Literal
from backend.database import execute_query, execute_update
from backend.models import PredictionRequest, PredictionResponse, PredictionHistory
from backend.services.experimental_models_service import (
    get_experimental_models_catalog,
    predict_experimental_tabular,
)
from backend.services.prediction_service import route_prediction, get_models_status
from backend.services.rbac_service import authorize_patient_clinical_access, get_current_user

logger = logging.getLogger(__name__)

# Create router for prediction endpoints
router = APIRouter()


@router.get("/models", response_model=Dict[str, Any])
async def get_available_models():
    """
    Get the status of all available trained ML models.
    """
    return get_models_status()


@router.post("/predict", response_model=PredictionResponse)
async def predict_disease(
    prediction: PredictionRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """
    Generate an evidence-backed disease prediction or health assessment
    using validated scikit-learn models (requires authenticated user).
    """
    if prediction.user_id != current_user["user_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: cannot submit predictions on behalf of another user.",
        )
    # 1. Verify user exists in database
    user_check = execute_query(
        "SELECT user_id FROM users WHERE user_id = %s",
        (prediction.user_id,)
    )
    if not user_check:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {prediction.user_id} was not found in the database. Cannot record prediction."
        )

    try:
        # Convert Pydantic model to dictionary
        request_dict = prediction.model_dump() if hasattr(prediction, "model_dump") else prediction.dict()
        
        # Route to appropriate model with strict feature checking
        result = route_prediction(request_dict)

        # Prepare values for database logging
        if prediction.symptoms:
            symptoms_str = ", ".join(prediction.symptoms)
        elif prediction.features:
            symptoms_str = ", ".join([f"{k}={v}" for k, v in list(prediction.features.items())[:8]])
        else:
            symptoms_str = "Clinical Parameters"
        predicted_disease = result.get("predicted_disease", "Unknown Condition")
        confidence = float(result.get("confidence", 0.0))
        prob_score = float(result.get("probability_score", confidence / 100.0))
        risk_info = result.get("risk_info", "")
        information = result.get("information", "")
        model_ver = result.get("model_version", "v2.0")

        # Save prediction record to MySQL prediction_history table
        try:
            insert_query = """
            INSERT INTO prediction_history (
                user_id, predicted_disease, confidence, symptoms, risk_info, information, model_version
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            execute_update(insert_query, (
                prediction.user_id,
                predicted_disease,
                confidence,
                symptoms_str,
                risk_info,
                information,
                model_ver
            ))
        except Exception as db_err:
            logger.warning(f"Failed to record prediction history in database: {db_err}")

        return PredictionResponse(
            user_id=prediction.user_id,
            predicted_disease=predicted_disease,
            confidence=confidence,
            probability_score=prob_score,
            risk_info=risk_info,
            information=information,
            model_connected=True,
            model_version=model_ver,
            risk_level=result.get("risk_level", "Low"),
            recommendations=result.get("recommendations", []),
            disclaimer=result.get("disclaimer", "Academic decision-support estimate. Not a clinical diagnosis.")
        )

    except ValueError as ve:
        # Validation error (missing required features or out-of-range clinical values)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(ve)
        )
    except RuntimeError as re:
        logger.error(f"Prediction model runtime error: {re}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Prediction service temporarily unavailable: {str(re)}"
        )
    except Exception as e:
        logger.error(f"Unexpected prediction failure: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during prediction processing."
        )


@router.get("/history/{user_id}", response_model=List[PredictionHistory])
async def get_prediction_history(
    user_id: int,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """
    Fetch prediction history for a user (requires Bearer auth + patient ownership or consented approved doctor).
    """
    authorize_patient_clinical_access(current_user, user_id, "prediction_history")
    # Verify user exists
    user_check = execute_query("SELECT user_id FROM users WHERE user_id = %s", (user_id,))
    if not user_check:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} was not found."
        )

    query = """
    SELECT history_id, user_id, predicted_disease, confidence, symptoms,
           risk_info, created_at
    FROM prediction_history
    WHERE user_id = %s
    ORDER BY created_at DESC
    """

    predictions = execute_query(query, (user_id,))

    # Convert symptoms string back to list and format timestamps for frontend
    for pred in predictions:
        if pred.get("symptoms"):
            pred["symptoms"] = [s.strip() for s in pred["symptoms"].split(",") if s.strip()]
        else:
            pred["symptoms"] = []
        if pred.get("confidence") is not None:
            pred["confidence"] = float(pred["confidence"])
        if pred.get("predicted_disease") is None:
            pred["predicted_disease"] = "Unknown"
        if pred.get("risk_info") is None:
            pred["risk_info"] = ""
        if pred.get("created_at"):
            pred["created_at"] = pred["created_at"].strftime("%Y-%m-%d %H:%M:%S")
        else:
            pred["created_at"] = ""

    return predictions


class ExperimentalPredictionRequest(BaseModel):
    user_id: int = Field(..., gt=0)
    disease_key: Literal["diabetes", "kidney"]
    variant: Literal["selected", "logistic_regression", "random_forest"] = "selected"
    features: Dict[str, Any]


@router.get("/experimental/models", response_model=Dict[str, Any])
async def get_experimental_models():
    """Return metadata and evaluation status for Task 29 isolated experimental candidates."""
    return get_experimental_models_catalog()


@router.post("/experimental/predict", response_model=Dict[str, Any])
async def predict_experimental(
    payload: ExperimentalPredictionRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Run isolated inference on Task 29 experimental diabetes or kidney models (never overwrites production)."""
    if int(payload.user_id) != int(current_user["user_id"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: cannot submit experimental predictions on behalf of another user.",
        )
    try:
        return predict_experimental_tabular(payload.disease_key, payload.features, payload.variant)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(fnf))
