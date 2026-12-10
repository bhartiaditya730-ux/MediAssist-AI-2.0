"""
Unified Explainable AI (XAI) Orchestration Service.
Coordinates production prediction consistency, SHAP, LIME, global importance,
and patient-friendly summaries without modifying production models or logging raw PII.
"""

import json
import os
import time
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from backend.database import execute_query
from backend.services.explanation_summary_service import generate_patient_friendly_summary
from backend.services.lime_explanation_service import explain_local_lime
from backend.services.prediction_service import get_registry, load_model
from backend.services.rbac_service import authorize_patient_clinical_access
from backend.services.shap_explanation_service import (
    SUPPORTED_XAI_MODELS,
    XAI_EXP_DIR,
    get_global_shap_importance,
    get_model_fingerprint,
    explain_local_shap,
)


def list_xai_supported_models() -> List[Dict[str, Any]]:
    """Return compatibility status for all models in model_registry.json."""
    reg_models = get_registry().get("models", {})
    out: List[Dict[str, Any]] = []
    for mid, meta in reg_models.items():
        if mid in SUPPORTED_XAI_MODELS and meta.get("status") == "active":
            spec = SUPPORTED_XAI_MODELS[mid]
            out.append({
                "model_id": mid,
                "title": meta.get("title", mid),
                "model_name": meta.get("model_name"),
                "xai_supported": True,
                "shap_explainer": spec["explainer_type"],
                "lime_supported": True,
                "feature_names": meta.get("feature_names", []),
                "class_labels": spec["class_labels"],
                "unavailable_reason": None,
            })
        else:
            out.append({
                "model_id": mid,
                "title": meta.get("title", mid),
                "model_name": meta.get("model_name"),
                "xai_supported": False,
                "shap_explainer": None,
                "lime_supported": False,
                "feature_names": meta.get("feature_names", []),
                "class_labels": [],
                "unavailable_reason": "Explanation is currently unavailable for this model (pending or unsupported artifact).",
            })
    return out


def _parse_prediction_record_features(
    prediction_id: int,
    current_user: Dict[str, Any],
    required_features: List[str],
) -> Dict[str, Any]:
    """Fetch prediction_history row after strict ownership/consent check and parse stored features."""
    rows = execute_query(
        "SELECT history_id, user_id, symptoms FROM prediction_history WHERE history_id = %s LIMIT 1",
        (prediction_id,),
    )
    if not rows:
        raise FileNotFoundError(f"Prediction record #{prediction_id} was not found.")

    rec = rows[0]
    authorize_patient_clinical_access(
        current_user=current_user,
        target_patient_id=int(rec["user_id"]),
        resource_type="prediction_history",
    )

    raw_sym = rec.get("symptoms") or ""
    parsed: Dict[str, Any] = {}
    for part in raw_sym.split(","):
        if "=" in part:
            k, v = part.split("=", 1)
            k = k.strip()
            v = v.strip()
            try:
                parsed[k] = float(v)
            except ValueError:
                parsed[k] = v

    missing = [f for f in required_features if f not in parsed]
    if missing:
        raise ValueError(
            f"Prediction record #{prediction_id} does not contain all {len(required_features)} raw input features "
            f"required for local explanation (missing: {', '.join(missing[:5])}). Please supply input features directly."
        )
    return parsed


def _validate_and_align_features(model_id: str, features: Dict[str, Any]) -> pd.DataFrame:
    """Validate feature presence and numerical safety without reordering or dropping columns."""
    reg_meta = get_registry().get("models", {}).get(model_id, {})
    required_features: List[str] = reg_meta.get("feature_names", [])
    if not required_features:
        raise ValueError(f"Feature contract missing for model '{model_id}'.")

    missing = [f for f in required_features if f not in features]
    if missing:
        raise ValueError(f"Missing required feature(s) for '{model_id}': {', '.join(missing)}")

    row: Dict[str, Any] = {}
    for f in required_features:
        val = features[f]
        if f in ("gender", "sex") and isinstance(val, str):
            v_low = val.strip().lower()
            if v_low in ("male", "m"):
                val = 1.0
            elif v_low in ("female", "f"):
                val = 0.0
            else:
                raise ValueError(f"Invalid {f} '{val}': expected Male/Female or 1/0.")
        if val is None:
            row[f] = np.nan
        else:
            try:
                num_val = float(val)
            except (TypeError, ValueError):
                raise ValueError(f"Invalid numeric value for '{f}': '{val}'.")
            if np.isnan(num_val) or np.isinf(num_val):
                raise ValueError(f"Feature '{f}' contains non-finite value.")
            row[f] = num_val
    return pd.DataFrame([row], columns=required_features)


def generate_xai_explanation(
    model_id: str,
    current_user: Dict[str, Any],
    features: Optional[Dict[str, Any]] = None,
    prediction_id: Optional[int] = None,
    explanation_method: str = "both",
    requested_class: int = 1,
) -> Dict[str, Any]:
    """Generate SHAP and/or LIME explanation alongside exact unmodified production prediction."""
    if model_id not in SUPPORTED_XAI_MODELS:
        raise ValueError("Explanation is currently unavailable for this model.")
    if explanation_method not in ("shap", "lime", "both"):
        raise ValueError("explanation_method must be one of: 'shap', 'lime', 'both'.")
    if requested_class not in (0, 1):
        raise ValueError("requested_class must be 0 or 1 for binary production models.")

    reg_meta = get_registry().get("models", {}).get(model_id, {})
    required_features: List[str] = reg_meta.get("feature_names", [])

    if features is None:
        if prediction_id is None:
            raise ValueError("Either 'features' or 'prediction_id' must be provided.")
        features = _parse_prediction_record_features(prediction_id, current_user, required_features)
    elif prediction_id is not None:
        # Still enforce ownership/consent if prediction_id was referenced
        rows = execute_query("SELECT user_id FROM prediction_history WHERE history_id = %s LIMIT 1", (prediction_id,))
        if not rows:
            raise FileNotFoundError(f"Prediction record #{prediction_id} was not found.")
        authorize_patient_clinical_access(
            current_user=current_user,
            target_patient_id=int(rows[0]["user_id"]),
            resource_type="prediction_history",
        )

    aligned_df = _validate_and_align_features(model_id, features)
    pipeline = load_model(model_id)
    if pipeline is None:
        raise FileNotFoundError(f"Production model '{model_id}' could not be loaded.")

    t0 = time.perf_counter()
    probs = pipeline.predict_proba(aligned_df)[0]
    pred_class = int(np.argmax(probs))
    explained_prob = float(probs[requested_class])

    shap_res = None
    lime_res = None
    if explanation_method in ("shap", "both"):
        shap_res = explain_local_shap(model_id, aligned_df, requested_class=requested_class)
    if explanation_method in ("lime", "both"):
        lime_res = explain_local_lime(model_id, aligned_df, requested_class=requested_class)

    class_labels = SUPPORTED_XAI_MODELS[model_id]["class_labels"]
    summary = generate_patient_friendly_summary(
        model_title=reg_meta.get("title", model_id),
        explained_class_label=class_labels[requested_class],
        predicted_prob=explained_prob,
        shap_result=shap_res,
        lime_result=lime_res,
    )

    total_sec = round(time.perf_counter() - t0, 4)

    # Record non-PII execution metadata in isolated XAI directory
    model_dir = os.path.join(XAI_EXP_DIR, model_id)
    os.makedirs(model_dir, exist_ok=True)
    with open(os.path.join(model_dir, "last_run_meta.json"), "w", encoding="utf-8") as f:
        json.dump(
            {
                "model_id": model_id,
                "model_fingerprint": get_model_fingerprint(model_id),
                "explanation_method": explanation_method,
                "requested_class": requested_class,
                "feature_names": required_features,
                "execution_time_sec": total_sec,
                "status": "success",
            },
            f,
            indent=2,
        )

    return {
        "status": "success",
        "model_id": model_id,
        "model_title": reg_meta.get("title", model_id),
        "model_name": reg_meta.get("model_name"),
        "model_fingerprint": get_model_fingerprint(model_id),
        "prediction": {
            "predicted_class": pred_class,
            "predicted_label": class_labels[pred_class],
            "probabilities": {class_labels[i]: round(float(probs[i]), 6) for i in range(len(class_labels))},
        },
        "explained_class_index": requested_class,
        "explained_class_label": class_labels[requested_class],
        "shap": shap_res,
        "lime": lime_res,
        "patient_friendly_summary": summary,
        "execution_time_sec": total_sec,
    }


def fetch_global_importance(model_id: str) -> Dict[str, Any]:
    """Return cached or freshly computed global SHAP feature importance."""
    return get_global_shap_importance(model_id)
