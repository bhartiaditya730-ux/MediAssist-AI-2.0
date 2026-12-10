"""
FastAPI ML Model Comparison & Experiment Tracking Routes.
"""

import base64
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from backend.services.chat_storage import verify_user_exists
from backend.services.rbac_service import get_current_user
from backend.services.experiment_storage import delete_user_experiment, list_user_experiments
from backend.services.ml_comparison_service import (
    DATASET_CONFIGS,
    delete_uploaded_dataset,
    get_algorithm_registry,
    inspect_dataset_profile,
    list_all_dataset_keys,
    run_comparison_experiment,
    save_uploaded_dataset,
)
from backend.services.user_ml_projects_service import (
    get_blood_cell_validation_summary,
    get_user_ml_project,
    list_user_ml_projects,
    run_project_experiment,
    upload_project_csv,
    upload_project_image_zip,
)
from backend.services.blood_cell_inference_service import (
    get_blood_cell_model_info,
    predict_blood_cell_image,
)

router = APIRouter()


class RunExperimentRequest(BaseModel):
    user_id: int = Field(..., gt=0)
    dataset_key: str = Field(..., min_length=2, max_length=64)
    algorithms: List[str] = Field(..., min_length=1)
    test_size: float = Field(0.20, ge=0.10, le=0.40)
    cv_folds: int = Field(5, ge=3, le=10)
    tuning_method: str = Field("none", pattern="^(none|grid_search|randomized_search)$")
    random_state: int = Field(42, ge=0, le=99999)
    save_artifacts: bool = Field(True)


class UploadDatasetRequest(BaseModel):
    user_id: int = Field(..., gt=0)
    title: str = Field(..., min_length=2, max_length=120)
    target_column: str = Field(..., min_length=1, max_length=100)
    filename: str = Field("dataset.csv", min_length=1, max_length=150)
    csv_content: str = Field(..., min_length=10)
    notes: str = Field("", max_length=500)


@router.get("/datasets")
async def list_datasets(user_id: Optional[int] = Query(None)) -> List[Dict[str, Any]]:
    """Return built-in datasets plus custom datasets owned by user_id (if provided)."""
    profiles = []
    for k in list_all_dataset_keys():
        try:
            prof = inspect_dataset_profile(k)
            if prof.get("is_custom") and (user_id is None or prof.get("owner_user_id") != user_id):
                continue
            profiles.append(prof)
        except Exception as exc:
            title = DATASET_CONFIGS[k]["title"] if k in DATASET_CONFIGS else k
            profiles.append({"dataset_key": k, "title": title, "error": str(exc)})
    return profiles


@router.post("/datasets/upload", status_code=status.HTTP_201_CREATED)
async def upload_dataset(payload: UploadDatasetRequest) -> Dict[str, Any]:
    """Validate and register a custom CSV dataset in the isolated experiments sandbox."""
    if not verify_user_exists(payload.user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    try:
        return save_uploaded_dataset(
            user_id=payload.user_id,
            title=payload.title,
            target_column=payload.target_column,
            filename=payload.filename,
            csv_content=payload.csv_content,
            notes=payload.notes,
        )
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to upload dataset.")


@router.delete("/datasets/{dataset_key}")
async def remove_uploaded_dataset(dataset_key: str, user_id: int = Query(..., gt=0)) -> Dict[str, Any]:
    """Delete a user-owned custom dataset (built-in datasets cannot be deleted)."""
    if not verify_user_exists(user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    if not delete_uploaded_dataset(dataset_key, user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Custom dataset not found or access denied.")
    return {"message": "Custom dataset deleted.", "dataset_key": dataset_key}


class ProjectCSVUploadRequest(BaseModel):
    user_id: int = Field(..., gt=0)
    filename: str = Field(..., min_length=1, max_length=150)
    csv_content: str = Field(..., min_length=10)


class ProjectZIPUploadRequest(BaseModel):
    user_id: int = Field(..., gt=0)
    filename: str = Field(..., min_length=1, max_length=150)
    zip_base64: str = Field(..., min_length=10)


class ProjectRunRequest(BaseModel):
    user_id: int = Field(..., gt=0)
    algorithms: List[str] = Field(..., min_length=1)
    test_size: float = Field(0.20, ge=0.10, le=0.40)
    cv_folds: int = Field(5, ge=3, le=10)
    random_state: int = Field(42, ge=0, le=99999)


@router.get("/user-projects")
async def get_user_projects() -> List[Dict[str, Any]]:
    """List the 3 integrated user ML projects with explicit availability/evaluation flags."""
    return list_user_ml_projects()


@router.get("/user-projects/{project_id}")
async def get_user_project_detail(project_id: str) -> Dict[str, Any]:
    try:
        return get_user_ml_project(project_id)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(ve))


@router.post("/user-projects/{project_id}/upload-csv")
async def upload_user_project_csv(project_id: str, payload: ProjectCSVUploadRequest) -> Dict[str, Any]:
    if not verify_user_exists(payload.user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    try:
        return upload_project_csv(project_id, payload.filename, payload.csv_content)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))


@router.get("/user-projects/blood_cell_classification/validation")
async def get_blood_cell_validation(
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Return user-scoped blood-cell dataset validation summary and sample previews."""
    return get_blood_cell_validation_summary(int(current_user["user_id"]))


class BloodCellPredictRequest(BaseModel):
    user_id: int = Field(..., gt=0)
    filename: str = Field(..., min_length=1, max_length=150)
    image_base64: str = Field(..., min_length=8)


@router.get("/user-projects/blood_cell_classification/model-info")
async def get_blood_cell_candidate_info(
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Return verified evaluation metrics and architecture info for the isolated blood cell model."""
    return get_blood_cell_model_info()


@router.post("/user-projects/blood_cell_classification/predict")
async def predict_blood_cell(
    payload: BloodCellPredictRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Run authenticated 8-class blood cell image classification using the isolated candidate model."""
    if int(current_user["user_id"]) != int(payload.user_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cross-user prediction request is forbidden.")
    try:
        raw = base64.b64decode(payload.image_base64, validate=True)
    except Exception:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid base64 image payload.")
    try:
        return predict_blood_cell_image(payload.filename, raw)
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(fnf))
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))


@router.post("/user-projects/{project_id}/upload-zip")
async def upload_user_project_zip(
    project_id: str,
    payload: ProjectZIPUploadRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    if int(current_user["user_id"]) != int(payload.user_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cross-user dataset upload is forbidden.")
    if not verify_user_exists(payload.user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    try:
        raw = base64.b64decode(payload.zip_base64, validate=True)
    except Exception:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid base64 ZIP payload.")
    try:
        return upload_project_image_zip(project_id, payload.filename, raw, user_id=int(current_user["user_id"]))
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))


@router.post("/user-projects/{project_id}/run")
async def run_user_project_experiment(project_id: str, payload: ProjectRunRequest) -> Dict[str, Any]:
    if not verify_user_exists(payload.user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    try:
        return run_project_experiment(
            project_id=project_id,
            algorithms=payload.algorithms,
            test_size=payload.test_size,
            cv_folds=payload.cv_folds,
            random_state=payload.random_state,
        )
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(fnf))
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))


@router.get("/algorithms")
async def list_algorithms() -> Dict[str, Any]:
    """Return modular algorithm registry and configurable hyperparameter grids."""
    return get_algorithm_registry()


@router.post("/run")
async def run_experiment(payload: RunExperimentRequest) -> Dict[str, Any]:
    """Run a fair multi-algorithm comparison on a single dataset and store results in MySQL."""
    if not verify_user_exists(payload.user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    try:
        return run_comparison_experiment(
            user_id=payload.user_id,
            dataset_key=payload.dataset_key,
            algorithms=payload.algorithms,
            test_size=payload.test_size,
            cv_folds=payload.cv_folds,
            tuning_method=payload.tuning_method,
            random_state=payload.random_state,
            save_artifacts=payload.save_artifacts,
        )
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(fnf))
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to execute comparison experiment.",
        )


@router.get("/experiments")
async def get_experiments(
    user_id: int = Query(..., gt=0),
    dataset_name: Optional[str] = Query(None),
) -> List[Dict[str, Any]]:
    """List saved experiments belonging to the authenticated user."""
    if not verify_user_exists(user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    return list_user_experiments(user_id, dataset_name=dataset_name)


@router.delete("/experiments/{experiment_id}")
async def remove_experiment(experiment_id: str, user_id: int = Query(..., gt=0)) -> Dict[str, Any]:
    """Delete an experiment owned by user_id."""
    if not verify_user_exists(user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    if not delete_user_experiment(experiment_id, user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Experiment not found or access denied.")
    return {"message": "Experiment deleted.", "experiment_id": experiment_id}
