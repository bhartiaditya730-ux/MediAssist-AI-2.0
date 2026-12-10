"""
Transformer Biomedical Text Classification Service (PubMedBERT).
Loads isolated candidate checkpoint from experiments/user_projects/transformer_healthcare_nlp/checkpoints/classifier/.
"""

import os
import time
from typing import Any, Dict, List
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from backend.services.medical_text_preprocessing import validate_medical_text

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLS_CKPT_DIR = os.path.join(
    PROJECT_ROOT, "experiments", "user_projects", "transformer_healthcare_nlp", "checkpoints", "classifier"
)
MAX_TOKEN_LENGTH = 96

_CLS_CACHE: Dict[str, Any] = {}


def _load_classifier_bundle() -> Dict[str, Any]:
    if "model" in _CLS_CACHE and "tokenizer" in _CLS_CACHE:
        return _CLS_CACHE
    if not os.path.isdir(CLS_CKPT_DIR) or not os.path.exists(os.path.join(CLS_CKPT_DIR, "config.json")):
        raise FileNotFoundError("Transformer classification checkpoint is not available.")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tokenizer = AutoTokenizer.from_pretrained(CLS_CKPT_DIR)
    model = AutoModelForSequenceClassification.from_pretrained(CLS_CKPT_DIR).to(device)
    model.eval()
    _CLS_CACHE["tokenizer"] = tokenizer
    _CLS_CACHE["model"] = model
    _CLS_CACHE["device"] = device
    return _CLS_CACHE


def classify_medical_text(raw_text: Any, max_length: int = MAX_TOKEN_LENGTH) -> Dict[str, Any]:
    """Classify biomedical/health text using the fine-tuned PubMedBERT sequence classifier."""
    cleaned = validate_medical_text(raw_text)
    bundle = _load_classifier_bundle()
    tokenizer = bundle["tokenizer"]
    model = bundle["model"]
    device = bundle["device"]

    full_ids = tokenizer.encode(cleaned, add_special_tokens=True)
    truncated = len(full_ids) > max_length

    t0 = time.perf_counter()
    enc = tokenizer(
        cleaned,
        truncation=True,
        padding=True,
        max_length=max_length,
        return_tensors="pt",
    )
    with torch.inference_mode():
        logits = model(
            input_ids=enc["input_ids"].to(device),
            attention_mask=enc["attention_mask"].to(device),
        ).logits
        probs = torch.softmax(logits, dim=-1).squeeze(0).cpu().tolist()
    inf_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    id2label = model.config.id2label
    prob_map = {str(id2label[i]): round(float(probs[i]), 6) for i in range(len(probs))}
    pred_idx = int(max(range(len(probs)), key=lambda i: probs[i]))

    return {
        "model_name": "PubMedBERT (SequenceClassification)",
        "predicted_label": str(id2label[pred_idx]),
        "confidence": round(float(probs[pred_idx]), 6),
        "probabilities": prob_map,
        "max_length": max_length,
        "truncated": truncated,
        "token_count": min(len(full_ids), max_length),
        "device": str(device),
        "inference_time_ms": inf_ms,
        "candidate_status": "candidate_isolated",
    }


def classify_medical_batch(texts: List[str], batch_size: int = 16, max_length: int = MAX_TOKEN_LENGTH) -> List[Dict[str, Any]]:
    """Run batched PubMedBERT sequence classification."""
    cleaned_list = [validate_medical_text(t) for t in texts]
    bundle = _load_classifier_bundle()
    tokenizer = bundle["tokenizer"]
    model = bundle["model"]
    device = bundle["device"]
    id2label = model.config.id2label

    results: List[Dict[str, Any]] = []
    for start in range(0, len(cleaned_list), batch_size):
        chunk = cleaned_list[start:start + batch_size]
        enc = tokenizer(
            chunk,
            truncation=True,
            padding=True,
            max_length=max_length,
            return_tensors="pt",
        )
        with torch.inference_mode():
            logits = model(
                input_ids=enc["input_ids"].to(device),
                attention_mask=enc["attention_mask"].to(device),
            ).logits
            probs_batch = torch.softmax(logits, dim=-1).cpu().tolist()
        for probs in probs_batch:
            pred_idx = int(max(range(len(probs)), key=lambda i: probs[i]))
            results.append({
                "predicted_label": str(id2label[pred_idx]),
                "confidence": round(float(probs[pred_idx]), 6),
                "probabilities": {str(id2label[i]): round(float(probs[i]), 6) for i in range(len(probs))},
            })
    return results
