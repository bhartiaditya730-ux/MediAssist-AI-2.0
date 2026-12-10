"""
Modular ML Model Comparison, Fair Evaluation, Cross-Validation & Hyperparameter Tuning Service.
Operates strictly on isolated experimental artifacts under experiments/ without modifying models/.
"""

import hashlib
import importlib.util
import io
import json
import os
import time
import uuid
from typing import Any, Dict, List, Optional, Tuple
import joblib
import numpy as np
import pandas as pd

from sklearn.calibration import calibration_curve
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    matthews_corrcoef,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import (
    GridSearchCV,
    RandomizedSearchCV,
    RepeatedStratifiedKFold,
    StratifiedKFold,
    cross_val_score,
    learning_curve,
    train_test_split,
)
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

from backend.services.experiment_storage import save_experiment_record

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXPERIMENTS_DIR = os.path.join(PROJECT_ROOT, "experiments")
UPLOADED_DATASETS_DIR = os.path.join(EXPERIMENTS_DIR, "uploaded_datasets")
UPLOADED_REGISTRY_PATH = os.path.join(UPLOADED_DATASETS_DIR, "registry.json")
os.makedirs(EXPERIMENTS_DIR, exist_ok=True)
os.makedirs(UPLOADED_DATASETS_DIR, exist_ok=True)

DATASET_CONFIGS: Dict[str, Dict[str, Any]] = {
    "heart_disease": {
        "title": "Heart Disease (Combined Multi-Cohort)",
        "path": os.path.join(PROJECT_ROOT, "data", "processed", "heart_combined_clean.csv"),
        "target_column": "target",
        "fallback_targets": ["num", "target"],
        "notes": "918 deduplicated rows across Cleveland, Hungarian, Switzerland, and VA cohorts; chol=0/trestbps=0 masked to NaN before training-fold imputation; source column excluded.",
    },
    "heart_disease_cleveland": {
        "title": "Heart Disease (Cleveland Cohort)",
        "path": os.path.join(PROJECT_ROOT, "data", "processed", "heart_cleveland_clean.csv"),
        "target_column": "target",
        "fallback_targets": ["num", "target"],
        "notes": "303-row Cleveland clinical cohort; small sample size yields higher cross-validation variance.",
    },
    "diabetes_pima": {
        "title": "Diabetes (PIMA Indians)",
        "path": os.path.join(PROJECT_ROOT, "data", "processed", "pima_diabetes_clean.csv"),
        "target_column": "Outcome",
        "fallback_targets": ["Outcome"],
        "notes": "768 rows; zero-coded missing measurements masked to NaN and median-imputed strictly inside training folds.",
    },
    "liver_disease": {
        "title": "Liver Disease (ILPD)",
        "path": os.path.join(PROJECT_ROOT, "data", "processed", "ilpd_liver_clean.csv"),
        "target_column": "target",
        "fallback_targets": ["target"],
        "exclude_columns": ["is_patient", "target"],
        "notes": "570 deduplicated rows with verified clinical header alignment; imbalanced classes (~71% positive); raw is_patient column excluded to prevent target leakage.",
    },
    "kidney_disease": {
        "title": "Chronic Kidney Disease (CKD)",
        "path": os.path.join(PROJECT_ROOT, "data", "processed", "kidney_ckd_clean.csv"),
        "target_column": "Class",
        "fallback_targets": ["Class", "target"],
        "exclude_columns": ["Class"],
        "notes": "Caveat: upstream source CSV (new_model.csv, 400 rows) was pre-imputed with global means prior to release.",
    },
    "nhanes_cardiometabolic": {
        "title": "NHANES 2013–2014 Cardiometabolic",
        "path": os.path.join(PROJECT_ROOT, "data", "features", "nhanes_2013_2014_adults.csv"),
        "target_column": "diabetes_risk_target",
        "fallback_targets": ["diabetes_risk_target", "diabetes_risk"],
        "exclude_columns": ["SEQN", "WTMEC2YR", "SDMVSTRA", "SDMVPSU", "diabetes_risk_target"],
        "notes": "5,581 Cycle 8 adults joined on SEQN; medications excluded to prevent target leakage; survey weights/strata excluded from predictive features (unweighted screening).",
    },
}


def _xgboost_available() -> bool:
    return importlib.util.find_spec("xgboost") is not None


def get_algorithm_registry() -> Dict[str, Dict[str, Any]]:
    """Return modular algorithm registry with parameter search grids."""
    reg: Dict[str, Dict[str, Any]] = {
        "logistic_regression": {
            "label": "Logistic Regression",
            "supports_proba": True,
            "param_grid": {
                "classifier__C": [0.1, 1.0, 10.0],
                "classifier__class_weight": [None, "balanced"],
            },
        },
        "random_forest": {
            "label": "Random Forest Classifier",
            "supports_proba": True,
            "param_grid": {
                "classifier__n_estimators": [100, 200],
                "classifier__max_depth": [3, 5, 8],
                "classifier__min_samples_split": [4, 8],
                "classifier__min_samples_leaf": [3, 6],
                "classifier__class_weight": [None, "balanced"],
            },
        },
        "decision_tree": {
            "label": "Decision Tree Classifier",
            "supports_proba": True,
            "param_grid": {
                "classifier__max_depth": [2, 3, 4, 5],
                "classifier__min_samples_split": [5, 10, 20],
                "classifier__min_samples_leaf": [4, 8, 15],
                "classifier__criterion": ["gini", "entropy"],
                "classifier__class_weight": [None, "balanced"],
            },
        },
        "svm_rbf": {
            "label": "Support Vector Machine (RBF)",
            "supports_proba": True,
            "param_grid": {
                "classifier__C": [0.5, 1.0, 5.0],
                "classifier__gamma": ["scale", "auto"],
                "classifier__class_weight": [None, "balanced"],
            },
        },
        "knn": {
            "label": "K-Nearest Neighbors (KNN)",
            "supports_proba": True,
            "param_grid": {
                "classifier__n_neighbors": [5, 9, 13, 17],
                "classifier__weights": ["uniform"],
            },
        },
        "gradient_boosting": {
            "label": "Gradient Boosting Classifier",
            "supports_proba": True,
            "param_grid": {
                "classifier__n_estimators": [50, 80, 120],
                "classifier__learning_rate": [0.03, 0.05, 0.1],
                "classifier__max_depth": [2],
                "classifier__subsample": [0.8, 1.0],
            },
        },
        "xgboost": {
            "label": "XGBoost Classifier",
            "available": _xgboost_available(),
            "supports_proba": True,
            "param_grid": {
                "classifier__n_estimators": [100, 200],
                "classifier__max_depth": [3, 5],
                "classifier__learning_rate": [0.05, 0.1],
            },
        },
    }
    for k, v in reg.items():
        v.setdefault("available", True)
    return reg


def _build_estimator(algo_key: str, random_state: int):
    if algo_key == "logistic_regression":
        return LogisticRegression(max_iter=1500, random_state=random_state)
    if algo_key == "random_forest":
        return RandomForestClassifier(n_estimators=150, random_state=random_state)
    if algo_key == "decision_tree":
        return DecisionTreeClassifier(max_depth=5, random_state=random_state)
    if algo_key == "svm_rbf":
        return SVC(kernel="rbf", probability=True, random_state=random_state)
    if algo_key == "knn":
        return KNeighborsClassifier(n_neighbors=7)
    if algo_key == "gradient_boosting":
        return GradientBoostingClassifier(random_state=random_state)
    if algo_key == "xgboost":
        if not _xgboost_available():
            raise ValueError("XGBoost is not installed in this environment.")
        from xgboost import XGBClassifier
        return XGBClassifier(eval_metric="logloss", random_state=random_state)
    raise ValueError(f"Unsupported algorithm key: {algo_key}")


def _load_uploaded_registry() -> Dict[str, Dict[str, Any]]:
    if not os.path.exists(UPLOADED_REGISTRY_PATH):
        return {}
    try:
        with open(UPLOADED_REGISTRY_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_uploaded_registry(reg: Dict[str, Dict[str, Any]]) -> None:
    with open(UPLOADED_REGISTRY_PATH, "w", encoding="utf-8") as f:
        json.dump(reg, f, indent=2)


def _get_dataset_cfg(dataset_key: str) -> Dict[str, Any]:
    if dataset_key in DATASET_CONFIGS:
        return {**DATASET_CONFIGS[dataset_key], "is_custom": False}
    uploaded = _load_uploaded_registry()
    if dataset_key in uploaded:
        return {**uploaded[dataset_key], "is_custom": True}
    raise ValueError(f"Unknown dataset '{dataset_key}'.")


def list_all_dataset_keys() -> List[str]:
    return list(DATASET_CONFIGS.keys()) + list(_load_uploaded_registry().keys())


def save_uploaded_dataset(
    user_id: int,
    title: str,
    target_column: str,
    filename: str,
    csv_content: str,
    notes: str = "",
) -> Dict[str, Any]:
    """Validate and store a custom CSV dataset in experiments/uploaded_datasets/ without touching models/."""
    clean_name = os.path.basename(filename or "dataset.csv")
    if not clean_name.lower().endswith(".csv"):
        raise ValueError("Only .csv files are supported.")
    raw_bytes = (csv_content or "").encode("utf-8")
    if len(raw_bytes) == 0:
        raise ValueError("Uploaded CSV file is empty.")
    if len(raw_bytes) > 10 * 1024 * 1024:
        raise ValueError("Uploaded CSV exceeds the 10 MB limit.")

    df = pd.read_csv(io.BytesIO(raw_bytes))
    if len(df) < 30:
        raise ValueError("Dataset must contain at least 30 rows for valid train/test splitting and CV.")
    if len(df.columns) < 2:
        raise ValueError("Dataset must contain at least 1 feature column and 1 target column.")
    if target_column not in df.columns:
        raise ValueError(f"Target column '{target_column}' was not found in CSV columns.")

    y_nonnull = df[target_column].dropna()
    vc = y_nonnull.value_counts()
    if len(vc) != 2:
        raise ValueError("Target column must contain exactly 2 distinct classes for binary comparison.")
    if int(vc.min()) < 10:
        raise ValueError("Each target class must have at least 10 samples for stratified cross-validation.")

    dataset_key = f"custom_{user_id}_{uuid.uuid4().hex[:8]}"
    dest_path = os.path.join(UPLOADED_DATASETS_DIR, f"{dataset_key}.csv")
    with open(dest_path, "wb") as f:
        f.write(raw_bytes)

    reg = _load_uploaded_registry()
    reg[dataset_key] = {
        "title": (title or clean_name).strip()[:120],
        "path": dest_path,
        "target_column": target_column,
        "fallback_targets": [target_column],
        "owner_user_id": int(user_id),
        "notes": (notes or f"User-uploaded CSV ({clean_name}) stored in experiments/uploaded_datasets/.").strip(),
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    _save_uploaded_registry(reg)
    return inspect_dataset_profile(dataset_key)


def delete_uploaded_dataset(dataset_key: str, user_id: int) -> bool:
    reg = _load_uploaded_registry()
    entry = reg.get(dataset_key)
    if not entry or int(entry.get("owner_user_id", -1)) != int(user_id):
        return False
    path = entry.get("path")
    if path and os.path.exists(path):
        try:
            os.remove(path)
        except OSError:
            pass
    reg.pop(dataset_key, None)
    _save_uploaded_registry(reg)
    return True


def inspect_dataset_profile(dataset_key: str) -> Dict[str, Any]:
    """Return dataset dimensions, fingerprint, class balance, missingness, and notes."""
    cfg = _get_dataset_cfg(dataset_key)
    path = cfg["path"]
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset file missing: {path}")

    with open(path, "rb") as f:
        fp = hashlib.sha256(f.read()).hexdigest()[:16]

    df = pd.read_csv(path)
    target_col = next((c for c in cfg["fallback_targets"] if c in df.columns), None)
    if not target_col:
        raise ValueError(f"Target column not found in {path}")

    excluded = set(cfg.get("exclude_columns", [])) | {target_col, "SEQN", "source"}
    feature_cols = [c for c in df.columns if c not in excluded]
    class_counts = df[target_col].value_counts().to_dict()
    return {
        "dataset_key": dataset_key,
        "title": cfg["title"],
        "is_custom": bool(cfg.get("is_custom", False)),
        "owner_user_id": cfg.get("owner_user_id"),
        "fingerprint": fp,
        "rows": int(len(df)),
        "feature_count": len(feature_cols),
        "feature_columns": feature_cols,
        "target_column": target_col,
        "class_distribution": {str(k): int(v) for k, v in class_counts.items()},
        "missing_values_total": int(df[feature_cols].isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "notes": cfg["notes"],
    }


def _load_xy(dataset_key: str) -> Tuple[pd.DataFrame, pd.Series, str, str]:
    profile = inspect_dataset_profile(dataset_key)
    cfg = _get_dataset_cfg(dataset_key)
    df = pd.read_csv(cfg["path"])
    target_col = profile["target_column"]
    feature_cols = profile["feature_columns"]
    df = df.dropna(subset=[target_col]).copy()
    X = df[feature_cols].copy()
    y_raw = df[target_col]
    if pd.api.types.is_numeric_dtype(y_raw):
        y = y_raw.astype(int).copy()
    else:
        classes = sorted(y_raw.astype(str).unique().tolist())
        mapping = {classes[0]: 0, classes[1]: 1}
        y = y_raw.astype(str).map(mapping).astype(int).copy()
    return X, y, target_col, profile["fingerprint"]


def _build_preprocessor(X: pd.DataFrame) -> ColumnTransformer:
    num_cols = X.select_dtypes(include=["number", "bool"]).columns.tolist()
    cat_cols = [c for c in X.columns if c not in num_cols]
    transformers = []
    if num_cols:
        transformers.append(
            (
                "num",
                Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]),
                num_cols,
            )
        )
    if cat_cols:
        transformers.append(
            (
                "cat",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("encoder", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                cat_cols,
            )
        )
    return ColumnTransformer(transformers=transformers)


def run_comparison_experiment(
    user_id: int,
    dataset_key: str,
    algorithms: List[str],
    test_size: float = 0.20,
    cv_folds: int = 5,
    tuning_method: str = "none",
    random_state: int = 42,
    save_artifacts: bool = True,
) -> Dict[str, Any]:
    """
    Fairly evaluate candidate algorithms on the exact same stratified split,
    training-fitted preprocessing, StratifiedKFold CV, and optional tuning.
    Never modifies production models/.
    """
    registry = get_algorithm_registry()
    valid_algos = [a for a in algorithms if a in registry and registry[a]["available"]]
    if not valid_algos:
        raise ValueError("Please select at least one available algorithm.")

    X, y, target_col, fingerprint = _load_xy(dataset_key)
    min_class_count = int(y.value_counts().min())
    safe_folds = max(3, min(int(cv_folds), min_class_count))

    # Consistent Stratified Train/Test Split across all algorithms
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=float(test_size), random_state=int(random_state), stratify=y
    )
    cv = StratifiedKFold(n_splits=safe_folds, shuffle=True, random_state=int(random_state))
    baseline_prevalence = round(float(y_test.mean()), 4)

    results_list: List[Dict[str, Any]] = []
    batch_id = uuid.uuid4().hex[:8]

    for algo_key in valid_algos:
        t0 = time.perf_counter()
        preprocessor = _build_preprocessor(X_train)
        base_est = _build_estimator(algo_key, random_state=int(random_state))
        pipe = Pipeline([("preprocessor", preprocessor), ("classifier", base_est)])

        best_params: Dict[str, Any] = {}
        if tuning_method == "grid_search":
            search = GridSearchCV(
                pipe,
                param_grid=registry[algo_key]["param_grid"],
                cv=cv,
                scoring="f1",
                n_jobs=1,
            )
            search.fit(X_train, y_train)
            fitted_pipe = search.best_estimator_
            best_params = search.best_params_
        elif tuning_method == "randomized_search":
            search = RandomizedSearchCV(
                pipe,
                param_distributions=registry[algo_key]["param_grid"],
                n_iter=6,
                cv=cv,
                scoring="f1",
                random_state=int(random_state),
                n_jobs=1,
            )
            search.fit(X_train, y_train)
            fitted_pipe = search.best_estimator_
            best_params = search.best_params_
        else:
            fitted_pipe = pipe.fit(X_train, y_train)
            best_params = {"default": "standard_config"}

        # Cross-validation on training split only (never using test set)
        cv_scores = cross_val_score(fitted_pipe, X_train, y_train, cv=cv, scoring="f1", n_jobs=1)

        # Repeated Stratified CV on training split when dataset size <= 2000
        repeated_cv_summary: Dict[str, Any] = {}
        if len(X_train) <= 2000:
            rc = RepeatedStratifiedKFold(n_splits=safe_folds, n_repeats=3, random_state=int(random_state))
            rc_scores = cross_val_score(fitted_pipe, X_train, y_train, cv=rc, scoring="f1", n_jobs=1)
            rc_mean = float(rc_scores.mean())
            rc_std = float(rc_scores.std())
            rc_ci95 = float(1.96 * rc_std / np.sqrt(len(rc_scores)))
            repeated_cv_summary = {
                "n_repeats": 3,
                "n_splits": safe_folds,
                "mean": round(rc_mean, 4),
                "std": round(rc_std, 4),
                "ci95": round(rc_ci95, 4),
            }

        # Learning curve on training split only
        lc_data: Dict[str, Any] = {}
        try:
            sizes, tr_lc, val_lc = learning_curve(
                fitted_pipe,
                X_train,
                y_train,
                cv=cv,
                train_sizes=np.linspace(0.2, 1.0, 5),
                scoring="f1",
                n_jobs=1,
            )
            lc_data = {
                "train_sizes": [int(s) for s in sizes],
                "train_mean": [round(float(x), 4) for x in tr_lc.mean(axis=1)],
                "train_std": [round(float(x), 4) for x in tr_lc.std(axis=1)],
                "val_mean": [round(float(x), 4) for x in val_lc.mean(axis=1)],
                "val_std": [round(float(x), 4) for x in val_lc.std(axis=1)],
            }
        except Exception:
            lc_data = {}

        duration = round(time.perf_counter() - t0, 3)

        # Training metrics (for overfitting/generalization gap analysis)
        y_tr_pred = fitted_pipe.predict(X_train)
        tr_acc = round(float(accuracy_score(y_train, y_tr_pred)), 4)
        tr_f1 = round(float(f1_score(y_train, y_tr_pred, zero_division=0)), 4)

        # Held-out Test metrics
        y_te_pred = fitted_pipe.predict(X_test)
        if hasattr(fitted_pipe, "predict_proba"):
            y_te_scores = fitted_pipe.predict_proba(X_test)[:, 1]
        elif hasattr(fitted_pipe, "decision_function"):
            y_te_scores = fitted_pipe.decision_function(X_test)
        else:
            y_te_scores = y_te_pred.astype(float)

        cm = confusion_matrix(y_test, y_te_pred)
        tn, fp, fn, tp = cm.ravel()
        spec = tn / (tn + fp) if (tn + fp) > 0 else 0.0

        te_acc = round(float(accuracy_score(y_test, y_te_pred)), 4)
        te_prec = round(float(precision_score(y_test, y_te_pred, zero_division=0)), 4)
        te_rec = round(float(recall_score(y_test, y_te_pred, zero_division=0)), 4)
        te_f1 = round(float(f1_score(y_test, y_te_pred, zero_division=0)), 4)
        te_bal_acc = round(float(balanced_accuracy_score(y_test, y_te_pred)), 4)
        te_roc = round(float(roc_auc_score(y_test, y_te_scores)), 4)
        te_pr = round(float(average_precision_score(y_test, y_te_scores)), 4)
        te_mcc = round(float(matthews_corrcoef(y_test, y_te_pred)), 4)

        fpr, tpr, _ = roc_curve(y_test, y_te_scores)
        pr_prec, pr_rec, _ = precision_recall_curve(y_test, y_te_scores)

        # Calibration & Threshold analysis (only when probability scores are available)
        brier_val: Optional[float] = None
        cal_data: Dict[str, Any] = {}
        threshold_rows: List[Dict[str, Any]] = []
        if hasattr(fitted_pipe, "predict_proba"):
            brier_val = round(float(brier_score_loss(y_test, y_te_scores)), 4)
            try:
                prob_true, prob_pred = calibration_curve(y_test, y_te_scores, n_bins=8, strategy="uniform")
                cal_data = {
                    "prob_true": [round(float(x), 4) for x in prob_true],
                    "prob_pred": [round(float(x), 4) for x in prob_pred],
                }
            except Exception:
                cal_data = {}

            for thr in [0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80]:
                y_thr = (y_te_scores >= thr).astype(int)
                cm_t = confusion_matrix(y_test, y_thr)
                tn_t, fp_t, fn_t, tp_t = cm_t.ravel()
                sens_t = tp_t / (tp_t + fn_t) if (tp_t + fn_t) > 0 else 0.0
                spec_t = tn_t / (tn_t + fp_t) if (tn_t + fp_t) > 0 else 0.0
                prec_t = precision_score(y_test, y_thr, zero_division=0)
                f1_t = f1_score(y_test, y_thr, zero_division=0)
                threshold_rows.append(
                    {
                        "threshold": thr,
                        "sensitivity": round(float(sens_t), 4),
                        "specificity": round(float(spec_t), 4),
                        "precision": round(float(prec_t), 4),
                        "f1_score": round(float(f1_t), 4),
                    }
                )

        # Feature importance (when supported + held-out permutation importance)
        feature_imp: List[Dict[str, Any]] = []
        try:
            perm = permutation_importance(
                fitted_pipe, X_test, y_test, n_repeats=5, random_state=int(random_state), scoring="f1"
            )
            for fname, imp_m in sorted(
                zip(X.columns.tolist(), perm.importances_mean.tolist()),
                key=lambda x: abs(x[1]),
                reverse=True,
            )[:12]:
                feature_imp.append({"feature": fname, "importance": round(float(imp_m), 4)})
        except Exception:
            feature_imp = []

        exp_id = f"exp_{dataset_key}_{algo_key}_{batch_id}"
        artifact_rel = ""
        if save_artifacts:
            exp_dir = os.path.join(EXPERIMENTS_DIR, exp_id)
            os.makedirs(exp_dir, exist_ok=True)
            artifact_abs = os.path.join(exp_dir, "model.joblib")
            joblib.dump(fitted_pipe, artifact_abs)
            artifact_rel = f"experiments/{exp_id}/model.joblib"

        metrics_payload = {
            "accuracy": te_acc,
            "precision": te_prec,
            "recall": te_rec,
            "f1_score": te_f1,
            "specificity": round(float(spec), 4),
            "balanced_accuracy": te_bal_acc,
            "roc_auc": te_roc,
            "pr_auc": te_pr,
            "mcc": te_mcc,
            "confusion_matrix": cm.tolist(),
            "tn": int(tn),
            "fp": int(fp),
            "fn": int(fn),
            "tp": int(tp),
            "train_accuracy": tr_acc,
            "train_f1": tr_f1,
            "cv_mean": round(float(cv_scores.mean()), 4),
            "cv_std": round(float(cv_scores.std()), 4),
            "cv_fold_scores": [round(float(s), 4) for s in cv_scores],
            "generalization_gap_f1": round(float(tr_f1 - te_f1), 4),
            "generalization_gap_acc": round(float(tr_acc - te_acc), 4),
            "training_duration_sec": duration,
            "baseline_prevalence": baseline_prevalence,
            "roc_curve": {"fpr": [round(float(x), 4) for x in fpr], "tpr": [round(float(x), 4) for x in tpr]},
            "pr_curve": {"precision": [round(float(x), 4) for x in pr_prec], "recall": [round(float(x), 4) for x in pr_rec]},
            "permutation_importance": feature_imp,
            "repeated_cv": repeated_cv_summary,
            "learning_curve": lc_data,
            "brier_score": brier_val,
            "calibration_curve": cal_data,
            "threshold_analysis": threshold_rows,
        }

        config_payload = {
            "test_size": float(test_size),
            "cv_folds": safe_folds,
            "tuning_method": tuning_method,
            "random_state": int(random_state),
            "train_rows": int(len(X_train)),
            "test_rows": int(len(X_test)),
            "best_params": {str(k): str(v) for k, v in best_params.items()},
        }

        save_experiment_record(
            experiment_id=exp_id,
            user_id=user_id,
            dataset_name=dataset_key,
            dataset_fingerprint=fingerprint,
            algorithm_name=registry[algo_key]["label"],
            target_column=target_col,
            configuration=config_payload,
            metrics=metrics_payload,
            best_params=best_params,
            artifact_path=artifact_rel,
            status="completed",
        )

        results_list.append(
            {
                "experiment_id": exp_id,
                "algorithm_key": algo_key,
                "algorithm_name": registry[algo_key]["label"],
                "configuration": config_payload,
                "metrics": metrics_payload,
                "artifact_path": artifact_rel,
            }
        )

    best_candidate = max(results_list, key=lambda r: r["metrics"]["cv_mean"])
    return {
        "batch_id": batch_id,
        "dataset_key": dataset_key,
        "dataset_title": _get_dataset_cfg(dataset_key)["title"],
        "dataset_fingerprint": fingerprint,
        "target_column": target_col,
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "cv_folds": safe_folds,
        "tuning_method": tuning_method,
        "best_cv_candidate": best_candidate["algorithm_name"],
        "results": results_list,
    }
