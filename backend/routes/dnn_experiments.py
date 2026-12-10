"""
Authenticated FastAPI Routes for PyTorch Deep Neural Network (ANN) Experiments.
Strictly isolated from production models/ and enforces per-user ownership.
"""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from backend.services.dnn_training_service import (
    get_dnn_experiment_detail,
    list_user_dnn_experiments,
    predict_with_dnn_candidate,
    train_and_evaluate_dnn,
    validate_dnn_dataset,
)
from backend.services.rbac_service import get_current_user

router = APIRouter()


class DNNValidateRequest(BaseModel):
    dataset_key: str = Field(..., min_length=2, max_length=64)
    target_column: Optional[str] = Field(None, max_length=64)


class DNNTrainRequest(BaseModel):
    dataset_key: str = Field(..., min_length=2, max_length=64)
    target_column: Optional[str] = Field(None, max_length=64)
    hidden_layers: List[int] = Field(default=[64, 32], min_length=1, max_length=6)
    learning_rate: float = Field(default=0.001, ge=1e-5, le=0.1)
    batch_size: int = Field(default=32, ge=4, le=512)
    epochs: int = Field(default=60, ge=5, le=300)
    dropout: float = Field(default=0.2, ge=0.0, le=0.85)
    weight_decay: float = Field(default=1e-4, ge=0.0, le=0.1)
    early_stopping_patience: int = Field(default=10, ge=2, le=50)
    use_batch_norm: bool = Field(default=True)
    val_size: float = Field(default=0.15, ge=0.05, le=0.30)
    test_size: float = Field(default=0.15, ge=0.10, le=0.35)
    random_state: int = Field(default=42, ge=0, le=100000)


class DNNPredictRequest(BaseModel):
    features: Dict[str, Any] = Field(..., min_length=1)


@router.post("/validate-dataset")
async def validate_dataset(
    payload: DNNValidateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Validate dataset schema, missing values, and class balance for DNN training."""
    uid = int(current_user["user_id"])
    try:
        return validate_dnn_dataset(
            dataset_key=payload.dataset_key,
            user_id=uid,
            target_column=payload.target_column,
        )
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(fnf))
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))


@router.post("/train")
async def train_dnn_experiment(
    payload: DNNTrainRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Train a configurable PyTorch ANN and compare fairly against traditional baselines."""
    uid = int(current_user["user_id"])
    try:
        return train_and_evaluate_dnn(
            user_id=uid,
            dataset_key=payload.dataset_key,
            target_column=payload.target_column,
            hidden_layers=payload.hidden_layers,
            learning_rate=payload.learning_rate,
            batch_size=payload.batch_size,
            epochs=payload.epochs,
            dropout=payload.dropout,
            weight_decay=payload.weight_decay,
            early_stopping_patience=payload.early_stopping_patience,
            use_batch_norm=payload.use_batch_norm,
            val_size=payload.val_size,
            test_size=payload.test_size,
            random_state=payload.random_state,
        )
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(fnf))
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to execute PyTorch DNN experiment.",
        )


@router.get("/experiments")
async def list_dnn_experiments(
    user_id: Optional[int] = Query(None, gt=0),
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> List[Dict[str, Any]]:
    """List saved PyTorch ANN experiments owned by the authenticated user."""
    auth_uid = int(current_user["user_id"])
    if user_id is not None and int(user_id) != auth_uid:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cross-user experiment access is forbidden.")
    return list_user_dnn_experiments(auth_uid)


@router.get("/experiments/{experiment_id}")
async def get_dnn_experiment(
    experiment_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Retrieve training history, config, and evaluation metrics for a user-owned DNN experiment."""
    uid = int(current_user["user_id"])
    try:
        return get_dnn_experiment_detail(experiment_id=experiment_id, user_id=uid)
    except PermissionError as pe:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(pe))
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(fnf))


@router.post("/experiments/{experiment_id}/predict")
async def predict_dnn_candidate(
    experiment_id: str,
    payload: DNNPredictRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Run candidate inference with a user-owned PyTorch ANN checkpoint."""
    uid = int(current_user["user_id"])
    try:
        return predict_with_dnn_candidate(
            experiment_id=experiment_id,
            user_id=uid,
            features=payload.features,
        )
    except PermissionError as pe:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(pe))
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(fnf))
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))
