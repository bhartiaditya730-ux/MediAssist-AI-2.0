"""
Patient-Friendly Explanation Summary Service.
Converts actual SHAP/LIME feature contributions into clear, non-causal,
educational language without fabricating medical thresholds or diagnoses.
"""

from typing import Any, Dict, List, Optional

XAI_DISCLAIMER = (
    "Educational Decision-Support Notice: These feature contributions describe how the "
    "machine learning model processed your input values. They do not establish a medical "
    "diagnosis, prove causation, or replace professional medical advice."
)


def generate_patient_friendly_summary(
    model_title: str,
    explained_class_label: str,
    predicted_prob: float,
    shap_result: Optional[Dict[str, Any]] = None,
    lime_result: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Build a dynamic, non-causal explanation summary derived strictly from actual XAI outputs."""
    pos_features: List[str] = []
    neg_features: List[str] = []

    if shap_result and shap_result.get("contributions"):
        for c in shap_result["contributions"]:
            val = float(c["shap_value"])
            if val > 1e-6 and len(pos_features) < 3:
                pos_features.append(c["feature"])
            elif val < -1e-6 and len(neg_features) < 3:
                neg_features.append(c["feature"])
    elif lime_result and lime_result.get("contributions"):
        for c in lime_result["contributions"]:
            val = float(c["lime_weight"])
            if val > 1e-6 and len(pos_features) < 3:
                pos_features.append(c["feature"])
            elif val < -1e-6 and len(neg_features) < 3:
                neg_features.append(c["feature"])

    parts: List[str] = [
        f"For the **{model_title}** screening model, the predicted probability for "
        f"**{explained_class_label}** is **{predicted_prob * 100:.1f}%**."
    ]

    if pos_features:
        parts.append(
            f"Input features that **increased** this predicted probability include: {', '.join(pos_features)}."
        )
    if neg_features:
        parts.append(
            f"Input features that **decreased** this predicted probability include: {', '.join(neg_features)}."
        )
    if not pos_features and not neg_features:
        parts.append("All input features had near-neutral influence on this prediction.")

    parts.append(
        "These values describe how the model weighted the inputs and do not prove medical causation or diagnose a disease."
    )

    return {
        "summary_text": " ".join(parts),
        "top_increasing_features": pos_features,
        "top_decreasing_features": neg_features,
        "disclaimer": XAI_DISCLAIMER,
    }
