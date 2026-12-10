"""
Task 29 - Phase 2: Experimental PIMA Diabetes Training Script
Trains leakage-free Logistic Regression and Random Forest pipelines on data/raw/diabetes.csv
and stores artifacts in models/experimental/diabetes/ without modifying production models.
"""

from datetime import datetime, timezone
import json
import os
import sys
from typing import Any, Dict, List

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.services.ml_transformers import ZeroToNaNTransformer

DATA_PATH = os.path.join(PROJECT_ROOT, "data", "raw", "diabetes.csv")
OUT_DIR = os.path.join(PROJECT_ROOT, "models", "experimental", "diabetes")

FEATURES: List[str] = [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
    "DiabetesPedigreeFunction",
    "Age",
]
ZERO_INVALID_COLS: List[str] = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
TARGET = "Outcome"


def _eval_model(name: str, pipe: Pipeline, X_train, y_train, X_test, y_test, cv) -> Dict[str, Any]:
    cv_res = cross_validate(
        pipe,
        X_train,
        y_train,
        cv=cv,
        scoring=["accuracy", "f1_macro", "roc_auc"],
        n_jobs=1,
    )
    pipe.fit(X_train, y_train)
    y_tr_pred = pipe.predict(X_train)
    y_te_pred = pipe.predict(X_test)
    y_te_prob = pipe.predict_proba(X_test)[:, 1]
    cm = confusion_matrix(y_test, y_te_pred).tolist()
    rep = classification_report(y_test, y_te_pred, target_names=["No Diabetes (0)", "Diabetes (1)"], digits=4)
    return {
        "model_name": name,
        "cv_accuracy_mean": round(float(np.mean(cv_res["test_accuracy"])), 4),
        "cv_f1_macro_mean": round(float(np.mean(cv_res["test_f1_macro"])), 4),
        "cv_roc_auc_mean": round(float(np.mean(cv_res["test_roc_auc"])), 4),
        "train_accuracy": round(float(accuracy_score(y_train, y_tr_pred)), 4),
        "train_f1_macro": round(float(f1_score(y_train, y_tr_pred, average="macro")), 4),
        "test_accuracy": round(float(accuracy_score(y_test, y_te_pred)), 4),
        "test_precision_macro": round(float(precision_score(y_test, y_te_pred, average="macro")), 4),
        "test_recall_macro": round(float(recall_score(y_test, y_te_pred, average="macro")), 4),
        "test_f1_macro": round(float(f1_score(y_test, y_te_pred, average="macro")), 4),
        "test_roc_auc": round(float(roc_auc_score(y_test, y_te_prob)), 4),
        "overfit_acc_gap": round(float(accuracy_score(y_train, y_tr_pred) - accuracy_score(y_test, y_te_pred)), 4),
        "confusion_matrix": cm,
        "classification_report": rep,
    }, pipe


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    df = pd.read_csv(DATA_PATH)
    assert list(df.columns) == FEATURES + [TARGET], f"Unexpected schema: {list(df.columns)}"

    X = df[FEATURES].copy()
    y = df[TARGET].astype(int).copy()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    lr_pipe = Pipeline([
        ("zero_mask", ZeroToNaNTransformer(ZERO_INVALID_COLS)),
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(C=1.0, max_iter=2000, random_state=42)),
    ])
    rf_pipe = Pipeline([
        ("zero_mask", ZeroToNaNTransformer(ZERO_INVALID_COLS)),
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("classifier", RandomForestClassifier(n_estimators=200, max_depth=6, class_weight="balanced", random_state=42)),
    ])

    lr_metrics, lr_fitted = _eval_model("LogisticRegression", lr_pipe, X_train, y_train, X_test, y_test, cv)
    rf_metrics, rf_fitted = _eval_model("RandomForest", rf_pipe, X_train, y_train, X_test, y_test, cv)

    best_key = "RandomForest" if rf_metrics["cv_f1_macro_mean"] > lr_metrics["cv_f1_macro_mean"] else "LogisticRegression"
    best_pipe = rf_fitted if best_key == "RandomForest" else lr_fitted

    joblib.dump(lr_fitted, os.path.join(OUT_DIR, "logistic_regression.joblib"))
    joblib.dump(rf_fitted, os.path.join(OUT_DIR, "random_forest.joblib"))
    joblib.dump(best_pipe, os.path.join(OUT_DIR, "model.joblib"))

    meta = {
        "task": "Task 29 Experimental Diabetes",
        "dataset": "data/raw/diabetes.csv",
        "dataset_rows": int(len(df)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "class_distribution": {str(k): int(v) for k, v in y.value_counts().to_dict().items()},
        "features": FEATURES,
        "zero_masked_columns": ZERO_INVALID_COLS,
        "target": TARGET,
        "class_mapping": {"0": "No Diabetes Risk", "1": "Diabetes Risk"},
        "random_state": 42,
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "selected_model": best_key,
        "models": {
            "LogisticRegression": {k: v for k, v in lr_metrics.items() if k != "classification_report"},
            "RandomForest": {k: v for k, v in rf_metrics.items() if k != "classification_report"},
        },
    }
    with open(os.path.join(OUT_DIR, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    with open(os.path.join(OUT_DIR, "classification_report.txt"), "w", encoding="utf-8") as f:
        f.write("=== Logistic Regression ===\n" + lr_metrics["classification_report"] + "\n")
        f.write("=== Random Forest ===\n" + rf_metrics["classification_report"] + "\n")

    print("DIABETES_EXP_OK | selected=", best_key)
    print("LR:", {k: v for k, v in lr_metrics.items() if k != "classification_report"})
    print("RF:", {k: v for k, v in rf_metrics.items() if k != "classification_report"})


if __name__ == "__main__":
    main()
