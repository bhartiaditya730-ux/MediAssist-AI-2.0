"""
Task 29 Experimental Models Service (Isolated Candidates).

Provides read-only catalog inspection and isolated inference for Task 29
experimental candidates stored under models/experimental/:
- diabetes (Logistic Regression & Random Forest, 8-feature Pima schema)
- kidney (Logistic Regression & Random Forest, 13-feature CKD schema)
- blood_cell (6-class ResNet18 + MLP head; excludes 'ig' and 'neutrophil')
- obesity (BLOCKED / NOT TESTED due to missing CSV)

Production models under models/ and the 8-class blood cell pipeline remain untouched.
"""

import io
import json
import logging
import os
from typing import Any, Dict, List, Optional

import joblib
import pandas as pd
from PIL import Image

from backend.services.prediction_service import CLINICAL_BOUNDS

logger = logging.getLogger(__name__)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EXP_DIR = os.path.join(BASE_DIR, "models", "experimental")

_EXP_TABULAR_CACHE: Dict[str, Any] = {}
_EXP_BC_CACHE: Dict[str, Any] = {}

_TABULAR_CONFIG = {
    "diabetes": {
        "prod_key": "diabetes_pima",
        "dir": "diabetes",
        "positive_label": "Diabetes Risk Detected (Experimental)",
        "negative_label": "Low Diabetes Risk (Experimental)",
        "variants": {
            "selected": "model.joblib",
            "logistic_regression": "logistic_regression.joblib",
            "random_forest": "random_forest.joblib",
        },
    },
    "kidney": {
        "prod_key": "kidney_disease",
        "dir": "kidney",
        "positive_label": "Chronic Kidney Disease Risk Detected (Experimental)",
        "negative_label": "Low Chronic Kidney Disease Risk (Experimental)",
        "variants": {
            "selected": "model.joblib",
            "logistic_regression": "logistic_regression.joblib",
            "random_forest": "random_forest.joblib",
        },
    },
}


def _read_json_safe(path: str) -> Optional[Dict[str, Any]]:
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_experimental_models_catalog() -> Dict[str, Any]:
    """Return status and evaluation metadata for all Task 29 experimental candidates."""
    catalog: Dict[str, Any] = {}
    for key, cfg in _TABULAR_CONFIG.items():
        meta_path = os.path.join(EXP_DIR, cfg["dir"], "metadata.json")
        meta = _read_json_safe(meta_path)
        catalog[key] = {
            "status": "experimental_ready" if meta else "unavailable",
            "production_model_key": cfg["prod_key"],
            "available_variants": [
                v for v, fname in cfg["variants"].items()
                if os.path.exists(os.path.join(EXP_DIR, cfg["dir"], fname))
            ],
            "metadata": meta or {},
        }

    bc_meta = _read_json_safe(os.path.join(EXP_DIR, "blood_cell", "metadata.json"))
    bc_ckpt = os.path.join(EXP_DIR, "blood_cell", "resnet18_6class.pt")
    catalog["blood_cell_6class"] = {
        "status": "experimental_ready" if (bc_meta and os.path.exists(bc_ckpt)) else "unavailable",
        "class_scope": "6-class (excludes 'ig' and 'neutrophil'; 8-class system remains primary)",
        "metadata": bc_meta or {},
    }

    catalog["obesity"] = {
        "status": "BLOCKED / NOT TESTED",
        "reason": "Required dataset ObesityDataSet_raw_and_data_sinthetic.csv is not present in data/.",
        "production_model_key": "obesity_classification",
    }
    return catalog


def predict_experimental_tabular(
    disease_key: str,
    raw_features: Dict[str, Any],
    variant: str = "selected",
) -> Dict[str, Any]:
    """Run isolated inference using an experimental diabetes or kidney pipeline."""
    if disease_key not in _TABULAR_CONFIG:
        raise ValueError(f"Unsupported experimental tabular disease '{disease_key}'. Choose 'diabetes' or 'kidney'.")

    cfg = _TABULAR_CONFIG[disease_key]
    if variant not in cfg["variants"]:
        raise ValueError(f"Unsupported variant '{variant}'. Choose from {list(cfg['variants'].keys())}.")

    model_path = os.path.join(EXP_DIR, cfg["dir"], cfg["variants"][variant])
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Experimental model artifact not found at '{model_path}'.")

    prod_key = cfg["prod_key"]
    bounds = CLINICAL_BOUNDS[prod_key]
    feature_order: List[str] = list(bounds.keys())

    if not isinstance(raw_features, dict):
        raise ValueError("Request 'features' must be a JSON object.")

    missing = [f for f in feature_order if f not in raw_features or raw_features[f] is None]
    if missing:
        raise ValueError(f"Missing required clinical feature(s): {', '.join(missing)}")

    clean_row: Dict[str, float] = {}
    for feat in feature_order:
        try:
            val = float(raw_features[feat])
        except (TypeError, ValueError):
            raise ValueError(f"Feature '{feat}' must be numeric; got {raw_features[feat]!r}.")
        lo, hi = bounds[feat]
        if val < lo or val > hi:
            raise ValueError(f"Feature '{feat}'={val} is outside clinical bounds [{lo}, {hi}].")
        clean_row[feat] = val

    cache_key = f"{disease_key}:{variant}"
    if cache_key not in _EXP_TABULAR_CACHE:
        _EXP_TABULAR_CACHE[cache_key] = joblib.load(model_path)
    pipe = _EXP_TABULAR_CACHE[cache_key]

    df = pd.DataFrame([clean_row], columns=feature_order)
    pred = int(pipe.predict(df)[0])
    prob = float(pipe.predict_proba(df)[0][1]) if hasattr(pipe, "predict_proba") else float(pred)

    return {
        "experimental_candidate": True,
        "disease_key": disease_key,
        "variant": variant,
        "predicted_class": pred,
        "predicted_label": cfg["positive_label"] if pred == 1 else cfg["negative_label"],
        "probability_positive": round(prob, 6),
        "confidence_percent": round(max(prob, 1.0 - prob) * 100.0, 2),
        "risk_level": "High" if prob >= 0.70 else ("Moderate" if prob >= 0.45 else "Low"),
        "disclaimer": "Experimental Task 29 candidate output only; production model remains primary.",
    }


def _load_6class_blood_cell():
    if "bundle" in _EXP_BC_CACHE:
        return _EXP_BC_CACHE["bundle"]

    ckpt_path = os.path.join(EXP_DIR, "blood_cell", "resnet18_6class.pt")
    if not os.path.exists(ckpt_path):
        raise FileNotFoundError("Experimental 6-class blood cell checkpoint is not available.")

    import torch
    import torch.nn as nn
    from torchvision import models, transforms

    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    classes: List[str] = ckpt["classes"]

    model = models.resnet18(weights=None)
    model.fc = nn.Sequential(
        nn.Dropout(0.25),
        nn.Linear(model.fc.in_features, len(classes)),
    )
    model.load_state_dict(ckpt["state_dict"])
    model.eval()

    tf = transforms.Compose([
        transforms.Resize((int(ckpt.get("img_size", 224)), int(ckpt.get("img_size", 224)))),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])

    bundle = {"model": model, "classes": classes, "tf": tf}
    _EXP_BC_CACHE["bundle"] = bundle
    return bundle


def predict_experimental_blood_cell_6class(filename: str, raw_bytes: bytes) -> Dict[str, Any]:
    """Run isolated 6-class blood cell inference using the Task 29 experimental model."""
    if len(raw_bytes) > 5 * 1024 * 1024:
        raise ValueError("Image size exceeds 5 MB limit.")
    ext = os.path.splitext(filename.lower())[1]
    if ext not in {".jpg", ".jpeg", ".png", ".bmp"}:
        raise ValueError("Unsupported image format. Use .jpg, .jpeg, .png, or .bmp.")

    try:
        img = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    except Exception:
        raise ValueError("Could not decode uploaded image file.")

    import torch

    bundle = _load_6class_blood_cell()
    tensor = bundle["tf"](img).unsqueeze(0)
    with torch.no_grad():
        logits = bundle["model"](tensor)
        probs = torch.softmax(logits, dim=1)[0].tolist()

    classes = bundle["classes"]
    prob_map = {cls: round(float(p), 6) for cls, p in zip(classes, probs)}
    best_idx = int(max(range(len(probs)), key=lambda i: probs[i]))

    return {
        "experimental_candidate": True,
        "model_id": "resnet18_6class_experimental",
        "class_scope": "6-class (excludes 'ig' and 'neutrophil')",
        "predicted_class": classes[best_idx],
        "confidence": round(float(probs[best_idx]), 6),
        "probabilities": prob_map,
        "disclaimer": "Experimental 6-class candidate only; 8-class system remains primary.",
    }
