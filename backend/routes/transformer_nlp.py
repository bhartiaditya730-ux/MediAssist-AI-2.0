"""
Authenticated FastAPI Routes for Transformer-Based Healthcare NLP (PubMedBERT).
Preserves RBAC, patient ownership, input limits, and zero raw medical text logging.
"""

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field, StrictStr
import torch
import transformers

from backend.services.medical_text_preprocessing import MAX_INPUT_LENGTH
from backend.services.nlp_comparison_service import (
    compare_task16_vs_task18,
    get_transformer_evaluation_summary,
)
from backend.services.rbac_service import get_current_user
from backend.services.transformer_classification_service import classify_medical_text
from backend.services.transformer_medical_nlp_service import analyze_with_transformer_context
from backend.services.transformer_ner_service import extract_transformer_ner

router = APIRouter()


class TransformerNLPRequest(BaseModel):
    text: StrictStr = Field(..., min_length=1, max_length=MAX_INPUT_LENGTH)
    user_id: Optional[int] = Field(None, gt=0)


def _check_user_ownership(payload: TransformerNLPRequest, current_user: Dict[str, Any]) -> None:
    if payload.user_id is not None and int(payload.user_id) != int(current_user["user_id"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cross-user transformer NLP request is forbidden.",
        )


@router.get("/health")
async def transformer_nlp_health() -> Dict[str, Any]:
    """Return Transformer NLP runtime readiness without exposing filesystem paths."""
    return {
        "status": "healthy",
        "transformers_version": getattr(transformers, "__version__", "unknown"),
        "torch_version": getattr(torch, "__version__", "unknown"),
        "cuda_available": torch.cuda.is_available(),
        "max_input_length": MAX_INPUT_LENGTH,
    }


@router.get("/model-info")
async def transformer_model_info(
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Return selected biomedical transformer architecture metadata."""
    return {
        "base_model": "microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext",
        "model_family": "PubMedBERT",
        "license": "MIT",
        "dataset": "tner/bc5cdr (BioCreative V CDR)",
        "classification_labels": ["general_biomedical", "disease_context", "chemical_or_combined"],
        "ner_entity_types": ["Disease", "Chemical"],
        "max_sequence_length": 96,
        "candidate_status": "candidate_isolated",
        "clinically_validated": False,
    }


@router.get("/evaluation")
async def transformer_evaluation(
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Return saved independent test-set evaluation metrics for PubMedBERT."""
    try:
        return get_transformer_evaluation_summary()
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(fnf))


@router.post("/classify")
async def transformer_classify(
    payload: TransformerNLPRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Run PubMedBERT biomedical text classification."""
    _check_user_ownership(payload, current_user)
    try:
        return classify_medical_text(payload.text)
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(fnf))
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))


@router.post("/ner")
async def transformer_ner(
    payload: TransformerNLPRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Run PubMedBERT BIO Named Entity Recognition with subword span reconstruction."""
    _check_user_ownership(payload, current_user)
    try:
        return extract_transformer_ner(payload.text)
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(fnf))
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))


@router.post("/analyze")
async def transformer_analyze(
    payload: TransformerNLPRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Run hybrid PubMedBERT + Task 16 contextual negation/temporal analysis."""
    _check_user_ownership(payload, current_user)
    try:
        return analyze_with_transformer_context(payload.text)
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(fnf))
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))


@router.post("/compare")
async def transformer_compare(
    payload: TransformerNLPRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Compare Task 16 (rule-based) vs Task 18 (PubMedBERT) side-by-side."""
    _check_user_ownership(payload, current_user)
    try:
        return compare_task16_vs_task18(payload.text)
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(fnf))
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))
