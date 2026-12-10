"""
Task 29 - Phase 3: Experimental UCI Kidney Disease Training Script
Trains leakage-free ColumnTransformer + Logistic Regression / Random Forest pipelines
on data/raw/new_model.csv (preserving exact 13-feature schema) under models/experimental/kidney/.
"""

from datetime import datetime, timezone
import json
import os
from typing import Any, Dict, List

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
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
DATA_PATH = os.path.join(PROJECT_ROOT, "data", "raw", "new_model.csv")
OUT_DIR = os.path.join(PROJECT_ROOT, "models", "experimental", "kidney")

FEATURES: List[str] = ["Bp", "Sg", "Al", "Su", "Rbc", "Bu", "Sc", "Sod", "Pot", "Hemo", "Wbcc", "Rbcc", "Htn"]
NUM_COLS: List[str] = ["Bp", "Sg", "Bu", "Sc", "Sod", "Pot", "Hemo", "Wbcc", "Rbcc"]
CAT_ORD_COLS: List[str] = ["Al", "Su", "Rbc", "Htn"]
TARGET = "Class"


def _build_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            ("num", Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]), NUM_COLS),
            ("cat_ord", Pipeline([("imputer", SimpleImputer(strategy="most_frequent"))]), CAT_ORD_COLS),
        ],
        remainder="drop",
    )


def _eval_model(name: str, pipe: Pipeline, X_train, y_train, X_test, y_test, cv) -> tuple[Dict[str, Any], Pipeline]:
    cv_res = cross_validate(pipe, X_train, y_train, cv=cv, scoring=["accuracy", "f1_macro", "roc_auc"], n_jobs=1)
    pipe.fit(X_train, y_train)
    y_tr_pred = pipe.predict(X_train)
    y_te_pred = pipe.predict(X_test)
    y_te_prob = pipe.predict_proba(X_test)[:, 1]
    cm = confusion_matrix(y_test, y_te_pred).tolist()
    rep = classification_report(y_test, y_te_pred, target_names=["Not CKD (0)", "CKD (1)"], digits=4)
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
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42, stratify=y)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    lr_pipe = Pipeline([
        ("preprocessor", _build_preprocessor()),
        ("classifier", LogisticRegression(max_iter=2000, class_weight="balanced", random_state=42)),
    ])
    rf_pipe = Pipeline([
        ("preprocessor", _build_preprocessor()),
        ("classifier", RandomForestClassifier(n_estimators=200, max_depth=8, class_weight="balanced", random_state=42)),
    ])

    lr_metrics, lr_fitted = _eval_model("LogisticRegression", lr_pipe, X_train, y_train, X_test, y_test, cv)
    rf_metrics, rf_fitted = _eval_model("RandomForest", rf_pipe, X_train, y_train, X_test, y_test, cv)

    best_key = "RandomForest" if rf_metrics["cv_f1_macro_mean"] >= lr_metrics["cv_f1_macro_mean"] else "LogisticRegression"
    best_pipe = rf_fitted if best_key == "RandomForest" else lr_fitted

    joblib.dump(lr_fitted, os.path.join(OUT_DIR, "logistic_regression.joblib"))
    joblib.dump(rf_fitted, os.path.join(OUT_DIR, "random_forest.joblib"))
    joblib.dump(best_pipe, os.path.join(OUT_DIR, "model.joblib"))

    meta = {
        "task": "Task 29 Experimental Kidney",
        "dataset": "data/raw/new_model.csv",
        "dataset_rows": int(len(df)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "class_distribution": {str(k): int(v) for k, v in y.value_counts().to_dict().items()},
        "features": FEATURES,
        "numeric_features": NUM_COLS,
        "categorical_ordinal_features": CAT_ORD_COLS,
        "target": TARGET,
        "class_mapping": {"0": "Low CKD Risk", "1": "CKD Risk"},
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

    print("KIDNEY_EXP_OK | selected=", best_key)
    print("LR:", {k: v for k, v in lr_metrics.items() if k != "classification_report"})
    print("RF:", {k: v for k, v in rf_metrics.items() if k != "classification_report"})


if __name__ == "__main__":
    main()
