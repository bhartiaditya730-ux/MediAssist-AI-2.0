"""
Reusable, Leak-Free Tabular Data Preprocessing Service for PyTorch DNN Experiments.
Fits all imputers, scalers, and encoders strictly on training data.
"""

import hashlib
import os
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, OneHotEncoder, StandardScaler

from backend.services.ml_comparison_service import DATASET_CONFIGS, _load_uploaded_registry

PIMA_ZERO_MISSING_COLS = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]


def _resolve_dataset_source(
    dataset_key: str,
    user_id: int,
    target_column_override: Optional[str] = None,
) -> Tuple[pd.DataFrame, str, List[str], Dict[str, Any]]:
    """Load dataset from built-in DATASET_CONFIGS or user-owned uploaded registry."""
    if dataset_key in DATASET_CONFIGS:
        cfg = DATASET_CONFIGS[dataset_key]
        path = cfg["path"]
        if not os.path.exists(path):
            raise FileNotFoundError(f"Dataset '{dataset_key}' file is unavailable.")
        df = pd.read_csv(path)
        target_col = target_column_override or cfg["target_column"]
        if not target_column_override and target_col not in df.columns:
            for fb in cfg.get("fallback_targets", []):
                if fb in df.columns:
                    target_col = fb
                    break
        exclude_cols = list(cfg.get("exclude_columns", []))
        meta = {
            "dataset_key": dataset_key,
            "title": cfg["title"],
            "source": "built_in",
            "notes": cfg.get("notes", ""),
        }
        return df, target_col, exclude_cols, meta

    uploaded = _load_uploaded_registry()
    entry = uploaded.get(dataset_key)
    if not entry:
        raise ValueError(f"Dataset '{dataset_key}' not found or access denied.")
    owner_id = entry.get("owner_user_id")
    if owner_id is not None and int(owner_id) != int(user_id):
        raise ValueError(f"Dataset '{dataset_key}' not found or access denied.")
    path = entry["path"]
    if not os.path.exists(path):
        raise FileNotFoundError(f"Uploaded dataset '{dataset_key}' file is missing.")
    df = pd.read_csv(path)
    target_col = target_column_override or entry["target_column"]
    exclude_cols = list(entry.get("exclude_columns", []))
    meta = {
        "dataset_key": dataset_key,
        "title": entry.get("title", dataset_key),
        "source": "user_uploaded",
        "notes": entry.get("notes", ""),
    }
    return df, target_col, exclude_cols, meta


def validate_and_inspect_dataset(
    dataset_key: str,
    user_id: int,
    target_column: Optional[str] = None,
) -> Dict[str, Any]:
    """Validate dataset schema, missing values, zero-coded nulls, and class balance."""
    df, resolved_target, exclude_cols, meta = _resolve_dataset_source(
        dataset_key, user_id=user_id, target_column_override=target_column
    )
    if df.empty or len(df) < 30:
        raise ValueError(f"Dataset must contain at least 30 rows for train/val/test splitting (found {len(df)}).")
    if not resolved_target or resolved_target not in df.columns:
        raise ValueError(f"Target column '{resolved_target}' does not exist in dataset '{dataset_key}'.")

    work_df = df.copy()
    # Mask PIMA zero-coded biological missing values if applicable
    zero_masked_cols: List[str] = []
    if dataset_key == "diabetes_pima" or set(PIMA_ZERO_MISSING_COLS).issubset(set(work_df.columns)):
        for col in PIMA_ZERO_MISSING_COLS:
            if col in work_df.columns:
                zero_cnt = int((work_df[col] == 0).sum())
                if zero_cnt > 0:
                    work_df[col] = work_df[col].replace(0, np.nan)
                    zero_masked_cols.append(col)

    drop_cols = set(exclude_cols) | {resolved_target}
    feature_cols = [c for c in work_df.columns if c not in drop_cols]
    if not feature_cols:
        raise ValueError("No feature columns remain after excluding target/excluded columns.")

    y_series = work_df[resolved_target].dropna()
    if len(y_series) < 30:
        raise ValueError("Too few non-null target rows for reliable splitting.")

    class_counts_raw = y_series.value_counts().to_dict()
    if len(class_counts_raw) < 2:
        raise ValueError("Target column must contain at least 2 distinct classes.")
    min_class_count = min(int(v) for v in class_counts_raw.values())
    if min_class_count < 5:
        raise ValueError(
            f"Each class must have at least 5 samples for stratified train/val/test splitting (min={min_class_count})."
        )

    numeric_cols = [c for c in feature_cols if pd.api.types.is_numeric_dtype(work_df[c])]
    categorical_cols = [c for c in feature_cols if c not in numeric_cols]
    missing_counts = {c: int(work_df[c].isna().sum()) for c in feature_cols if int(work_df[c].isna().sum()) > 0}

    max_c = max(int(v) for v in class_counts_raw.values())
    imbalance_ratio = round(max_c / max(min_class_count, 1), 3)
    task_type = "binary" if len(class_counts_raw) == 2 else "multiclass"

    fingerprint = hashlib.sha256(
        f"{dataset_key}|{len(work_df)}|{','.join(feature_cols)}|{resolved_target}".encode("utf-8")
    ).hexdigest()[:16]

    return {
        "valid": True,
        "dataset_key": dataset_key,
        "title": meta["title"],
        "source": meta["source"],
        "notes": meta["notes"],
        "rows": int(len(work_df)),
        "feature_count": int(len(feature_cols)),
        "feature_columns": feature_cols,
        "numeric_columns": numeric_cols,
        "categorical_columns": categorical_cols,
        "target_column": resolved_target,
        "task_type": task_type,
        "num_classes": int(len(class_counts_raw)),
        "class_distribution": {str(k): int(v) for k, v in class_counts_raw.items()},
        "imbalance_ratio": imbalance_ratio,
        "missing_values_per_feature": missing_counts,
        "total_missing_cells": int(sum(missing_counts.values())),
        "zero_masked_columns": zero_masked_cols,
        "dataset_fingerprint": fingerprint,
    }


def prepare_stratified_splits_and_preprocessor(
    dataset_key: str,
    user_id: int,
    target_column: Optional[str] = None,
    val_size: float = 0.15,
    test_size: float = 0.15,
    random_state: int = 42,
) -> Dict[str, Any]:
    """
    Create stratified train/val/test splits and fit ColumnTransformer strictly on X_train.
    The test set remains completely untouched during preprocessing and training.
    """
    if not (0.05 <= val_size <= 0.30 and 0.10 <= test_size <= 0.35 and (val_size + test_size) < 0.60):
        raise ValueError("val_size must be in [0.05, 0.30], test_size in [0.10, 0.35], and val_size + test_size < 0.60.")

    info = validate_and_inspect_dataset(dataset_key, user_id=user_id, target_column=target_column)
    df, resolved_target, exclude_cols, _ = _resolve_dataset_source(
        dataset_key, user_id=user_id, target_column_override=target_column
    )

    work_df = df.dropna(subset=[resolved_target]).copy()
    for col in info["zero_masked_columns"]:
        if col in work_df.columns:
            work_df[col] = work_df[col].replace(0, np.nan)

    feature_cols = info["feature_columns"]
    numeric_cols = info["numeric_columns"]
    categorical_cols = info["categorical_columns"]

    X = work_df[feature_cols].copy()
    y_raw = work_df[resolved_target].copy()

    label_encoder = LabelEncoder()
    y = label_encoder.fit_transform(y_raw.astype(str))
    class_names = [str(c) for c in label_encoder.classes_]

    # Step 1: Hold out untouched test set
    X_train_val, X_test, y_train_val, y_test = train_test_split(
        X, y, test_size=test_size, stratify=y, random_state=random_state
    )

    # Step 2: Split remaining train_val into train and val
    relative_val = val_size / (1.0 - test_size)
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_val, y_train_val, test_size=relative_val, stratify=y_train_val, random_state=random_state
    )

    # Step 3: Build ColumnTransformer and fit ONLY on X_train
    transformers = []
    if numeric_cols:
        num_pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ])
        transformers.append(("num", num_pipe, numeric_cols))
    if categorical_cols:
        cat_pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ])
        transformers.append(("cat", cat_pipe, categorical_cols))

    preprocessor = ColumnTransformer(transformers=transformers, remainder="drop")
    X_train_proc = preprocessor.fit_transform(X_train).astype(np.float32)
    X_val_proc = preprocessor.transform(X_val).astype(np.float32)
    X_test_proc = preprocessor.transform(X_test).astype(np.float32)

    try:
        transformed_feature_names = [str(n) for n in preprocessor.get_feature_names_out()]
    except Exception:
        transformed_feature_names = [f"f_{i}" for i in range(X_train_proc.shape[1])]

    preprocessing_config = {
        "numeric_imputer": "median",
        "numeric_scaler": "StandardScaler",
        "categorical_imputer": "most_frequent",
        "categorical_encoder": "OneHotEncoder(handle_unknown='ignore')",
        "fitted_on": "train_split_only",
        "val_size": float(val_size),
        "test_size": float(test_size),
        "random_state": int(random_state),
        "input_dim": int(X_train_proc.shape[1]),
        "raw_feature_columns": feature_cols,
        "numeric_columns": numeric_cols,
        "categorical_columns": categorical_cols,
        "transformed_feature_names": transformed_feature_names,
        "class_names": class_names,
        "zero_masked_columns": info["zero_masked_columns"],
    }

    return {
        "dataset_metadata": info,
        "preprocessing_config": preprocessing_config,
        "preprocessor": preprocessor,
        "label_encoder": label_encoder,
        "X_train": X_train_proc,
        "X_val": X_val_proc,
        "X_test": X_test_proc,
        "y_train": y_train.astype(np.int64),
        "y_val": y_val.astype(np.int64),
        "y_test": y_test.astype(np.int64),
        "split_sizes": {
            "train": int(len(y_train)),
            "val": int(len(y_val)),
            "test": int(len(y_test)),
        },
    }
