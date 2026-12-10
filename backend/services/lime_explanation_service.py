"""
LIME Tabular Explanation Service for MediAssist AI 2.0.
Uses LimeTabularExplainer wrapped around the exact production sklearn Pipeline
so preprocessing and predictions match the production model 100%.
"""

import time
from typing import Any, Dict, List
import numpy as np
import pandas as pd
from lime.lime_tabular import LimeTabularExplainer

from backend.services.prediction_service import get_registry, load_model
from backend.services.shap_explanation_service import (
    SUPPORTED_XAI_MODELS,
    get_model_fingerprint,
    load_reference_dataframe,
)


def explain_local_lime(
    model_id: str,
    features_df: pd.DataFrame,
    requested_class: int = 1,
    num_samples: int = 400,
    random_state: int = 42,
) -> Dict[str, Any]:
    """Generate a reproducible local LIME explanation for a single prediction."""
    if model_id not in SUPPORTED_XAI_MODELS:
        raise ValueError(f"LIME explanation is unavailable for unsupported model '{model_id}'.")

    t0 = time.perf_counter()
    pipeline = load_model(model_id)
    if pipeline is None:
        raise FileNotFoundError(f"Production model '{model_id}' could not be loaded.")

    reg = get_registry().get("models", {}).get(model_id, {})
    original_features: List[str] = reg.get("feature_names", list(features_df.columns))
    aligned_row = features_df[original_features].copy()

    ref_df = load_reference_dataframe(model_id, max_rows=150, random_state=random_state)

    # Encode categorical columns to integer codes for LimeTabularExplainer,
    # and decode back to original strings inside predict_fn before calling pipeline.
    cat_indices: List[int] = []
    cat_names: Dict[int, List[str]] = {}
    cat_maps: Dict[str, Dict[str, int]] = {}
    inv_cat_maps: Dict[str, Dict[int, str]] = {}

    ref_num = ref_df.copy()
    row_num = aligned_row.copy()

    for idx, col in enumerate(original_features):
        if not pd.api.types.is_numeric_dtype(ref_df[col]):
            cats = sorted(ref_df[col].dropna().astype(str).unique().tolist())
            val_str = str(aligned_row.iloc[0][col])
            if val_str not in cats:
                cats.append(val_str)
            c2i = {c: i for i, c in enumerate(cats)}
            i2c = {i: c for i, c in enumerate(cats)}
            cat_indices.append(idx)
            cat_names[idx] = cats
            cat_maps[col] = c2i
            inv_cat_maps[col] = i2c

            ref_num[col] = ref_df[col].astype(str).map(c2i).fillna(0).astype(float)
            row_num[col] = aligned_row[col].astype(str).map(c2i).fillna(0).astype(float)
        else:
            med = float(ref_df[col].median()) if not ref_df[col].dropna().empty else 0.0
            ref_num[col] = pd.to_numeric(ref_df[col], errors="coerce").fillna(med).astype(float)
            row_num[col] = pd.to_numeric(aligned_row[col], errors="coerce").fillna(med).astype(float)

    class_labels = SUPPORTED_XAI_MODELS[model_id]["class_labels"]

    def _predict_fn(arr_2d: np.ndarray) -> np.ndarray:
        df_pert = pd.DataFrame(arr_2d, columns=original_features)
        for c, i2c in inv_cat_maps.items():
            df_pert[c] = np.round(df_pert[c]).astype(int).map(lambda k: i2c.get(k, i2c[0]))
        return pipeline.predict_proba(df_pert)

    explainer = LimeTabularExplainer(
        training_data=ref_num.to_numpy(dtype=float),
        feature_names=original_features,
        class_names=class_labels,
        categorical_features=cat_indices if cat_indices else None,
        categorical_names=cat_names if cat_names else None,
        mode="classification",
        discretize_continuous=True,
        random_state=random_state,
    )

    exp = explainer.explain_instance(
        data_row=row_num.iloc[0].to_numpy(dtype=float),
        predict_fn=_predict_fn,
        labels=(requested_class,),
        num_features=len(original_features),
        num_samples=num_samples,
    )

    raw_list = exp.as_list(label=requested_class)
    contributions = []
    for rule_str, weight in raw_list:
        matched_feat = next(
            (f for f in sorted(original_features, key=len, reverse=True) if f in rule_str),
            rule_str,
        )
        contributions.append({
            "feature": matched_feat,
            "condition": rule_str,
            "lime_weight": round(float(weight), 6),
            "direction": "increases_probability" if weight >= 0 else "decreases_probability",
        })

    local_pred = exp.local_pred[0] if getattr(exp, "local_pred", None) is not None else None
    intercept = exp.intercept.get(requested_class) if hasattr(exp, "intercept") else None

    return {
        "method": "lime",
        "explainer_name": "LimeTabularExplainer",
        "model_id": model_id,
        "model_fingerprint": get_model_fingerprint(model_id),
        "explained_class_index": requested_class,
        "explained_class_label": class_labels[requested_class] if requested_class < len(class_labels) else str(requested_class),
        "num_samples": num_samples,
        "random_state": random_state,
        "local_fidelity_r2": round(float(exp.score), 6) if getattr(exp, "score", None) is not None else None,
        "local_prediction": round(float(local_pred), 6) if local_pred is not None else None,
        "intercept": round(float(intercept), 6) if intercept is not None else None,
        "contributions": contributions,
        "execution_time_sec": round(time.perf_counter() - t0, 4),
    }
