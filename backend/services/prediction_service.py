"""
Prediction Service Module (Updated for Phase 8 Multi-Disease Registry)

Loads newly validated scikit-learn Pipeline artifacts from D:\\python_ml_project\\models\\
and enforces exact feature contracts from models/model_registry.json:
1. Heart Disease Screening (heart_disease / heart_disease_cleveland)
2. PIMA Diabetes Screening (diabetes_pima)
3. Liver Disease Screening (liver_disease - ILPD with corrected headers)
4. Chronic Kidney Disease Screening (kidney_disease - new_model.csv)
5. NHANES Cardiometabolic Diabetes Screening (nhanes_cardiometabolic)

Pending Modules (Datasets Missing):
- Obesity Level Classification (obesity_classification) -> HTTP 503
- Blood Cell Cancer Image Classification (blood_cell_cancer) -> HTTP 503
"""

import os
import json
import logging
import joblib
import pandas as pd
from typing import Dict, Any, List, Tuple

logger = logging.getLogger(__name__)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MODELS_DIR = os.path.join(BASE_DIR, "models")
REGISTRY_PATH = os.path.join(MODELS_DIR, "model_registry.json")

_MODELS: Dict[str, Any] = {}
_REGISTRY: Dict[str, Any] = {}


def get_registry() -> Dict[str, Any]:
    global _REGISTRY
    if not _REGISTRY and os.path.exists(REGISTRY_PATH):
        with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
            _REGISTRY = json.load(f)
    return _REGISTRY


def load_model(task_key: str):
    """Lazily load and cache a validated scikit-learn Pipeline from models/<task_key>/model.joblib."""
    if task_key in _MODELS:
        return _MODELS[task_key]

    path = os.path.join(MODELS_DIR, task_key, "model.joblib")
    if not os.path.exists(path):
        logger.warning(f"Model artifact not found for '{task_key}'")
        return None

    try:
        model = joblib.load(path)
        _MODELS[task_key] = model
        logger.info(f"Loaded ML model '{task_key}' from {path}")
        return model
    except Exception as e:
        logger.error(f"Error loading model '{task_key}': {e}")
        return None


def get_models_status() -> Dict[str, Any]:
    """Return status, feature contracts, and metrics for all active and pending models."""
    reg = get_registry().get("models", {})
    status = {}
    for key, meta in reg.items():
        if meta.get("status") == "pending":
            status[key] = {
                "loaded": False,
                "status": "pending",
                "title": meta.get("title", key),
                "reason": meta.get("reason", "Dataset missing"),
            }
        else:
            model = load_model(key)
            status[key] = {
                "loaded": model is not None,
                "status": "active" if model is not None else "unavailable",
                "title": meta.get("title", key),
                "model_name": meta.get("model_name", ""),
                "version": meta.get("model_version", "2.0.0"),
                "feature_order": meta.get("feature_order", []),
                "best_test_metrics": meta.get("best_test_metrics", {}),
            }
    return status


# Clinical bounds: {feature: (min_val, max_val)}
CLINICAL_BOUNDS: Dict[str, Dict[str, Tuple[float, float]]] = {
    "heart_disease": {
        "age": (18, 110), "sex": (0, 1), "cp": (1, 4), "trestbps": (60, 260),
        "chol": (80, 700), "fbs": (0, 1), "restecg": (0, 2), "thalach": (50, 230),
        "exang": (0, 1), "oldpeak": (-3.0, 10.0), "slope": (1, 3), "ca": (0, 3), "thal": (3, 7),
    },
    "heart_disease_cleveland": {
        "age": (18, 110), "sex": (0, 1), "cp": (1, 4), "trestbps": (60, 260),
        "chol": (80, 700), "fbs": (0, 1), "restecg": (0, 2), "thalach": (50, 230),
        "exang": (0, 1), "oldpeak": (-3.0, 10.0), "slope": (1, 3), "ca": (0, 3), "thal": (3, 7),
    },
    "diabetes_pima": {
        "Pregnancies": (0, 25), "Glucose": (30, 500), "BloodPressure": (30, 250),
        "SkinThickness": (1, 100), "Insulin": (1, 900), "BMI": (10, 80),
        "DiabetesPedigreeFunction": (0.01, 3.0), "Age": (18, 110),
    },
    "liver_disease": {
        "age": (1, 110), "gender": (0, 1), "tot_bilirubin": (0.1, 80.0),
        "direct_bilirubin": (0.0, 30.0), "alkphos": (20, 2500), "sgpt": (5, 2500),
        "sgot": (5, 5000), "tot_proteins": (2.0, 12.0), "albumin": (0.5, 7.0),
        "ag_ratio": (0.1, 4.0),
    },
    "kidney_disease": {
        "Bp": (40, 220), "Sg": (1.000, 1.035), "Al": (0, 5), "Su": (0, 5),
        "Rbc": (0, 1), "Bu": (1, 450), "Sc": (0.1, 80.0), "Sod": (90, 180),
        "Pot": (1.5, 12.0), "Hemo": (2.0, 20.0), "Wbcc": (1000, 35000),
        "Rbcc": (1.5, 9.0), "Htn": (0, 1),
    },
    "nhanes_cardiometabolic": {
        "RIDAGEYR": (20, 110), "gender": (0, 1), "BMXBMI": (10, 80),
        "BMXWAIST": (40, 200), "BPXSY1": (60, 260), "BPXDI1": (30, 160),
        "LBXTC": (50, 600), "LBDHDD": (10, 150),
    },
}


RECOMMENDATIONS_MAP = {
    "heart_disease": {
        "high": [
            "Consult a cardiologist for a comprehensive cardiovascular workup (ECG, echocardiogram, or stress testing).",
            "Monitor resting blood pressure and lipid profile regularly.",
            "Avoid strenuous exertion until medically cleared."
        ],
        "low": [
            "Maintain heart-healthy aerobic activity and a balanced diet low in saturated fats.",
            "Continue routine annual cardiovascular checkups."
        ]
    },
    "diabetes_pima": {
        "high": [
            "Schedule a confirmatory Fasting Plasma Glucose (FPG) or HbA1c laboratory test.",
            "Consult a primary care physician or endocrinologist for metabolic evaluation.",
            "Monitor carbohydrate intake and engage in regular physical activity."
        ],
        "low": [
            "Maintain balanced nutrition and healthy body weight.",
            "Continue routine preventive metabolic screenings."
        ]
    },
    "liver_disease": {
        "high": [
            "Consult a hepatologist or primary physician to review liver function tests (bilirubin, ALT/SGPT, AST/SGOT, ALP).",
            "Avoid alcohol and unprescribed hepatotoxic medications.",
            "Consider follow-up abdominal imaging if clinically advised."
        ],
        "low": [
            "Maintain hydration, balanced nutrition, and moderate lifestyle habits.",
            "Avoid excessive alcohol or unnecessary over-the-counter painkillers."
        ]
    },
    "kidney_disease": {
        "high": [
            "Consult a nephrologist for confirmatory eGFR, serum creatinine, and urinalysis testing.",
            "Monitor blood pressure closely and follow clinician guidance on sodium and protein intake."
        ],
        "low": [
            "Maintain adequate hydration and monitor blood pressure periodically.",
            "Avoid chronic overuse of NSAIDs without medical supervision."
        ]
    },
    "nhanes_cardiometabolic": {
        "high": [
            "Schedule an HbA1c and fasting blood glucose test with your healthcare provider.",
            "Discuss blood pressure, waist circumference, and cholesterol management strategies."
        ],
        "low": [
            "Continue balanced nutrition, regular physical activity, and annual preventive checkups."
        ]
    },
}


def run_validated_inference(task_key: str, raw_features: Dict[str, Any]) -> Dict[str, Any]:
    reg = get_registry().get("models", {})
    meta = reg.get(task_key)
    if not meta:
        raise ValueError(f"Unknown prediction task: '{task_key}'.")

    if meta.get("status") == "pending":
        raise RuntimeError(
            f"{meta.get('title', task_key)} is currently PENDING: {meta.get('reason', 'Required dataset unavailable.')}"
        )

    model = load_model(task_key)
    if model is None:
        raise RuntimeError(f"Model artifact for '{task_key}' could not be loaded.")

    feature_order = meta["feature_order"]
    if not isinstance(raw_features, dict):
        raise ValueError("Request 'features' must be a JSON object mapping feature names to values.")

    # Check missing features (no silent defaults!)
    missing = [f for f in feature_order if f not in raw_features or raw_features[f] is None or raw_features[f] == ""]
    if missing:
        raise ValueError(
            f"Missing required feature(s) for {meta['title']}: {', '.join(missing)}. "
            "All contract features must be explicitly provided."
        )

    # Validate numeric conversions & physiological bounds
    bounds = CLINICAL_BOUNDS.get(task_key, {})
    clean_row = {}
    for feat in feature_order:
        val = raw_features[feat]
        # Allow string gender labels for convenience if valid, convert cleanly
        if feat in ("gender", "sex") and isinstance(val, str):
            v_low = val.strip().lower()
            if v_low in ("male", "m"):
                val = 1
            elif v_low in ("female", "f"):
                val = 0
            else:
                raise ValueError(f"Invalid {feat} '{val}': expected Male/Female or 1/0.")
        try:
            num_val = float(val)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid numeric value for '{feat}': '{val}'.")

        if feat in bounds:
            lo, hi = bounds[feat]
            if not (lo <= num_val <= hi):
                raise ValueError(f"Out-of-range value for '{feat}': {num_val} (expected between {lo} and {hi}).")
        clean_row[feat] = num_val

    input_df = pd.DataFrame([clean_row], columns=feature_order)
    pred = int(model.predict(input_df)[0])
    prob_pos = float(model.predict_proba(input_df)[0][1])
    prob_pct = round(prob_pos * 100, 2)

    target_map = meta.get("target_mapping", {"0": "Low Risk", "1": "Elevated Risk"})
    predicted_label = target_map.get(str(pred), "Risk Detected" if pred == 1 else "Low Risk")

    if pred == 1 or prob_pos >= 0.50:
        risk_level = "High" if prob_pos >= 0.75 else "Moderate"
        rec_key = "high"
    else:
        risk_level = "Low"
        rec_key = "low"

    rec_group = "heart_disease" if task_key.startswith("heart_disease") else task_key
    recommendations = RECOMMENDATIONS_MAP.get(rec_group, {}).get(rec_key, [])

    test_m = meta.get("best_test_metrics", {})
    risk_info = (
        f"Estimated statistical model probability for positive class: {prob_pct}% "
        f"(Risk Tier: {risk_level}). This is a model-estimated score based on your inputs, "
        f"not a medically confirmed diagnosis."
    )
    info = (
        f"Model: {meta.get('model_name')} v{meta.get('model_version')} | "
        f"Dataset: {meta.get('dataset_name')} | "
        f"Test ROC-AUC: {test_m.get('roc_auc', 'N/A')}, Sensitivity: {test_m.get('recall_sensitivity', 'N/A')}, "
        f"Specificity: {test_m.get('specificity', 'N/A')}."
    )
    if meta.get("notes"):
        info += f" Note: {meta['notes']}"

    return {
        "predicted_disease": predicted_label,
        "confidence": prob_pct,
        "probability_score": round(prob_pos, 4),
        "risk_level": risk_level,
        "risk_info": risk_info,
        "information": info,
        "model_version": f"{meta.get('model_name')}-v{meta.get('model_version')}",
        "model_connected": True,
        "recommendations": recommendations,
        "disclaimer": (
            "Educational decision-support estimation only. Not a clinical diagnosis, "
            "medical confirmation, or treatment plan. Always consult a qualified healthcare professional."
        ),
    }


def route_prediction(request_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Route prediction_type to the corresponding validated model pipeline."""
    pred_type = str(request_dict.get("prediction_type", "")).strip().lower()
    features = request_dict.get("features") or {}

    if pred_type in ("heart", "heart_disease"):
        choice = str(request_dict.get("model_choice", "combined")).strip().lower()
        task_key = "heart_disease_cleveland" if choice == "cleveland" else "heart_disease"
        return run_validated_inference(task_key, features)

    if pred_type in ("diabetes", "diabetes_pima", "pima"):
        return run_validated_inference("diabetes_pima", features)

    if pred_type in ("liver", "liver_disease", "ilpd"):
        return run_validated_inference("liver_disease", features)

    if pred_type in ("kidney", "kidney_disease", "ckd"):
        return run_validated_inference("kidney_disease", features)

    if pred_type in ("nhanes", "nhanes_cardiometabolic", "cardiometabolic"):
        return run_validated_inference("nhanes_cardiometabolic", features)

    if pred_type in ("obesity", "obesity_classification"):
        return run_validated_inference("obesity_classification", features)

    if pred_type in ("blood_cell", "blood_cell_cancer"):
        return run_validated_inference("blood_cell_cancer", features)

    raise ValueError(
        f"Unsupported prediction_type: '{pred_type}'. Supported active types: "
        "'heart_disease', 'diabetes', 'liver_disease', 'kidney_disease', 'nhanes_cardiometabolic'. "
        "Pending types: 'obesity', 'blood_cell_cancer'."
    )
