"""
SHAP Explanation Service for MediAssist AI 2.0.
Supports exact LinearExplainer (LogisticRegression), exact TreeExplainer (RandomForest),
and bounded-background KernelExplainer (CalibratedClassifierCV/SVM) without modifying models/.
"""

import hashlib
import json
import os
import time
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
import shap

from backend.services.ml_comparison_service import DATASET_CONFIGS
from backend.services.prediction_service import get_registry, load_model

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
XAI_EXP_DIR = os.path.join(PROJECT_ROOT, "experiments", "user_projects", "explainable_ai")
os.makedirs(XAI_EXP_DIR, exist_ok=True)

SUPPORTED_XAI_MODELS: Dict[str, Dict[str, Any]] = {
    "diabetes_pima": {"explainer_type": "linear", "class_labels": ["Low Risk (0)", "Elevated Risk (1)"]},
    "liver_disease": {"explainer_type": "tree", "class_labels": ["Low Risk (0)", "Elevated Risk (1)"]},
    "nhanes_cardiometabolic": {"explainer_type": "tree", "class_labels": ["Low Risk (0)", "Elevated Risk (1)"]},
    "heart_disease": {"explainer_type": "kernel", "class_labels": ["Low Risk (0)", "Elevated Risk (1)"]},
    "heart_disease_cleveland": {"explainer_type": "kernel", "class_labels": ["Low Risk (0)", "Elevated Risk (1)"]},
    "kidney_disease": {"explainer_type": "kernel", "class_labels": ["Low Risk (0)", "Elevated Risk (1)"]},
}


_FP_CACHE: Dict[str, Tuple[int, str]] = {}
_EXPLAINER_CACHE: Dict[Tuple[str, str], Tuple[Any, str]] = {}


def get_model_fingerprint(model_id: str) -> str:
    """Compute SHA-256 fingerprint of the production model artifact (cached by mtime_ns)."""
    path = os.path.join(PROJECT_ROOT, "models", model_id, "model.joblib")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Model artifact for '{model_id}' not found.")
    mtime_ns = os.stat(path).st_mtime_ns
    cached = _FP_CACHE.get(model_id)
    if cached and cached[0] == mtime_ns:
        return cached[1]
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    fp = h.hexdigest()[:16]
    _FP_CACHE[model_id] = (mtime_ns, fp)
    return fp


def load_reference_dataframe(model_id: str, max_rows: int = 80, random_state: int = 42) -> pd.DataFrame:
    """Load bounded reference feature sample from the model's documented dataset."""
    if model_id not in DATASET_CONFIGS:
        raise ValueError(f"Reference dataset unavailable for '{model_id}'.")
    cfg = DATASET_CONFIGS[model_id]
    path = cfg["path"]
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset file for '{model_id}' not found.")
    df = pd.read_csv(path)
    reg = get_registry().get("models", {}).get(model_id, {})
    feature_names = reg.get("feature_names", [])
    if not feature_names:
        raise ValueError(f"Feature contract missing for '{model_id}'.")

    # Align columns cleanly (handle raw vs clean column casing if needed)
    missing = [c for c in feature_names if c not in df.columns]
    if missing:
        raise ValueError(f"Reference dataset for '{model_id}' is missing columns: {missing}")

    sub = df[feature_names].copy()
    if len(sub) > max_rows:
        sub = sub.sample(n=max_rows, random_state=random_state)
    return sub.reset_index(drop=True)


def _map_transformed_to_original_shap(
    shap_vec: np.ndarray,
    preprocessor: Any,
    original_features: List[str],
) -> Dict[str, float]:
    """
    Aggregate transformed feature SHAP values (e.g. OneHotEncoder columns)
    back onto original input feature names, preserving additive sum.
    """
    try:
        trans_names = [str(n) for n in preprocessor.get_feature_names_out()]
    except Exception:
        trans_names = [f"f_{i}" for i in range(len(shap_vec))]

    agg = {f: 0.0 for f in original_features}
    if len(trans_names) == len(original_features):
        for orig, val in zip(original_features, shap_vec):
            agg[orig] = float(val)
        return agg

    for tname, val in zip(trans_names, shap_vec):
        # ColumnTransformer names look like 'num__age' or 'cat__gender_Male'
        clean = tname.split("__", 1)[-1]
        matched = None
        for orig in sorted(original_features, key=len, reverse=True):
            if clean == orig or clean.startswith(f"{orig}_"):
                matched = orig
                break
        if matched is not None:
            agg[matched] += float(val)
    return agg


def _extract_class_shap_and_base(
    shap_values: Any,
    expected_value: Any,
    class_idx: int,
) -> Tuple[np.ndarray, float]:
    """Normalize SHAP output across 2D, 3D, and list-of-arrays formats."""
    if isinstance(shap_values, list):
        sv = np.asarray(shap_values[class_idx], dtype=float)
    else:
        arr = np.asarray(shap_values, dtype=float)
        if arr.ndim == 3:
            sv = arr[:, :, class_idx]
        else:
            sv = arr

    if isinstance(expected_value, (list, np.ndarray)):
        ev_arr = np.asarray(expected_value, dtype=float).ravel()
        base = float(ev_arr[class_idx] if len(ev_arr) > class_idx else ev_arr[0])
    else:
        base = float(expected_value)
    return sv, base


def _build_shap_explainer(model_id: str, pipeline: Any, bg_trans: np.ndarray) -> Tuple[Any, str]:
    """Instantiate the model-appropriate SHAP explainer."""
    spec = SUPPORTED_XAI_MODELS[model_id]
    etype = spec["explainer_type"]
    clf = pipeline.named_steps["classifier"]

    if etype == "linear":
        return shap.LinearExplainer(clf, bg_trans), "LinearExplainer"
    if etype == "tree":
        return shap.TreeExplainer(clf), "TreeExplainer"

    # KernelExplainer for CalibratedClassifierCV(SVC) with bounded k=35 background
    bg_small = bg_trans[:35] if len(bg_trans) > 35 else bg_trans
    return shap.KernelExplainer(clf.predict_proba, bg_small), "KernelExplainer"


def explain_local_shap(
    model_id: str,
    features_df: pd.DataFrame,
    requested_class: int = 1,
) -> Dict[str, Any]:
    """Generate a local SHAP explanation for a single input row."""
    if model_id not in SUPPORTED_XAI_MODELS:
        raise ValueError(f"SHAP explanation is unavailable for unsupported model '{model_id}'.")

    t0 = time.perf_counter()
    pipeline = load_model(model_id)
    if pipeline is None:
        raise FileNotFoundError(f"Production model '{model_id}' could not be loaded.")

    reg = get_registry().get("models", {}).get(model_id, {})
    original_features: List[str] = reg.get("feature_names", list(features_df.columns))
    aligned_df = features_df[original_features].copy()

    preprocessor = pipeline.named_steps["preprocessor"]
    X_trans = np.asarray(preprocessor.transform(aligned_df), dtype=float)

    fp = get_model_fingerprint(model_id)
    cached_exp = _EXPLAINER_CACHE.get((model_id, fp))
    if cached_exp is not None:
        explainer, explainer_name = cached_exp
    else:
        bg_df = load_reference_dataframe(model_id, max_rows=60, random_state=42)
        bg_trans = np.asarray(preprocessor.transform(bg_df[original_features]), dtype=float)
        explainer, explainer_name = _build_shap_explainer(model_id, pipeline, bg_trans)
        _EXPLAINER_CACHE[(model_id, fp)] = (explainer, explainer_name)
    if explainer_name == "KernelExplainer":
        raw_sv = explainer.shap_values(X_trans, nsamples=80, silent=True)
    else:
        raw_sv = explainer.shap_values(X_trans)

    sv_2d, base_val = _extract_class_shap_and_base(raw_sv, explainer.expected_value, requested_class)
    sv_row = sv_2d[0] if sv_2d.ndim == 2 else sv_2d.ravel()

    orig_shap = _map_transformed_to_original_shap(sv_row, preprocessor, original_features)
    contributions = [
        {
            "feature": fname,
            "feature_value": None if pd.isna(aligned_df.iloc[0][fname]) else (
                float(aligned_df.iloc[0][fname]) if isinstance(aligned_df.iloc[0][fname], (int, float, np.number))
                else str(aligned_df.iloc[0][fname])
            ),
            "shap_value": round(float(orig_shap[fname]), 6),
            "direction": "increases_probability" if orig_shap[fname] >= 0 else "decreases_probability",
        }
        for fname in original_features
    ]
    contributions.sort(key=lambda x: abs(x["shap_value"]), reverse=True)

    # Additive consistency check in explainer's output space (log-odds for Linear, prob for Tree/Kernel)
    shap_sum = float(np.sum(sv_row))
    reconstructed = base_val + shap_sum
    clf = pipeline.named_steps["classifier"]
    if explainer_name == "LinearExplainer":
        target_val = float(clf.decision_function(X_trans)[0])
        output_space = "log_odds"
    else:
        target_val = float(clf.predict_proba(X_trans)[0][requested_class])
        output_space = "probability"
    additive_diff = round(abs(reconstructed - target_val), 6)

    duration_sec = round(time.perf_counter() - t0, 4)
    class_labels = SUPPORTED_XAI_MODELS[model_id]["class_labels"]

    return {
        "method": "shap",
        "explainer_name": explainer_name,
        "model_id": model_id,
        "model_fingerprint": get_model_fingerprint(model_id),
        "explained_class_index": requested_class,
        "explained_class_label": class_labels[requested_class] if requested_class < len(class_labels) else str(requested_class),
        "output_space": output_space,
        "base_value": round(base_val, 6),
        "shap_sum": round(shap_sum, 6),
        "reconstructed_output": round(reconstructed, 6),
        "model_output": round(target_val, 6),
        "additive_consistency_diff": additive_diff,
        "contributions": contributions,
        "execution_time_sec": duration_sec,
    }


def get_global_shap_importance(model_id: str, force_recompute: bool = False) -> Dict[str, Any]:
    """Compute or load cached global mean(|SHAP|) importance for a supported production model."""
    if model_id not in SUPPORTED_XAI_MODELS:
        raise ValueError(f"Global SHAP importance is unavailable for unsupported model '{model_id}'.")

    fp = get_model_fingerprint(model_id)
    model_xai_dir = os.path.join(XAI_EXP_DIR, model_id)
    os.makedirs(model_xai_dir, exist_ok=True)
    cache_path = os.path.join(model_xai_dir, "global_importance.json")

    if not force_recompute and os.path.exists(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                cached = json.load(f)
            if cached.get("model_fingerprint") == fp:
                return cached
        except Exception:
            pass

    t0 = time.perf_counter()
    pipeline = load_model(model_id)
    if pipeline is None:
        raise FileNotFoundError(f"Production model '{model_id}' could not be loaded.")

    reg = get_registry().get("models", {}).get(model_id, {})
    original_features: List[str] = reg.get("feature_names", [])
    preprocessor = pipeline.named_steps["preprocessor"]

    sample_n = 25 if SUPPORTED_XAI_MODELS[model_id]["explainer_type"] == "kernel" else 75
    sample_df = load_reference_dataframe(model_id, max_rows=sample_n, random_state=42)
    X_trans = np.asarray(preprocessor.transform(sample_df[original_features]), dtype=float)

    explainer, explainer_name = _build_shap_explainer(model_id, pipeline, X_trans)
    if explainer_name == "KernelExplainer":
        raw_sv = explainer.shap_values(X_trans, nsamples=60, silent=True)
    else:
        raw_sv = explainer.shap_values(X_trans)

    sv_2d, _ = _extract_class_shap_and_base(raw_sv, explainer.expected_value, class_idx=1)
    per_sample_orig = [
        _map_transformed_to_original_shap(sv_2d[i], preprocessor, original_features)
        for i in range(len(sv_2d))
    ]
    mean_abs = {
        f: round(float(np.mean([abs(row[f]) for row in per_sample_orig])), 6)
        for f in original_features
    }
    ranked = sorted(
        [{"feature": f, "mean_abs_shap": val} for f, val in mean_abs.items()],
        key=lambda x: x["mean_abs_shap"],
        reverse=True,
    )

    result = {
        "model_id": model_id,
        "model_fingerprint": fp,
        "explainer_name": explainer_name,
        "sample_count": len(sample_df),
        "explained_class_index": 1,
        "explained_class_label": SUPPORTED_XAI_MODELS[model_id]["class_labels"][1],
        "global_importance": ranked,
        "execution_time_sec": round(time.perf_counter() - t0, 4),
    }

    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    return result
