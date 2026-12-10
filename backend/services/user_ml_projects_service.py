"""
User Trained ML Projects Integration Service (Task 9.1).
Integrates the user's three personal ML notebooks (Blood Cell Image Classification,
Obesity Level Classification, and PIMA Indians Diabetes) with strict data-leakage
prevention, isolated candidate artifacts under experiments/user_projects/, and
explicit availability/evaluation status tracking.
"""

import base64
import hashlib
import io
import json
import os
import shutil
import time
import uuid
import zipfile
from typing import Any, Dict, List, Optional

import joblib
import numpy as np
import pandas as pd
from PIL import Image
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, OneHotEncoder, StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
USER_PROJECTS_DATA_DIR = os.path.join(PROJECT_ROOT, "data", "user_ml_projects")
NOTEBOOKS_DIR = os.path.join(USER_PROJECTS_DATA_DIR, "notebooks")
DATASETS_DIR = os.path.join(USER_PROJECTS_DATA_DIR, "datasets")
METADATA_PATH = os.path.join(USER_PROJECTS_DATA_DIR, "metadata", "projects.json")
EXPERIMENTS_USER_DIR = os.path.join(PROJECT_ROOT, "experiments", "user_projects")

ALLOWED_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp"}
UNSAFE_EXTS = {".exe", ".bat", ".cmd", ".ps1", ".sh", ".dll", ".js", ".vbs", ".py"}
EXPECTED_BLOOD_CLASSES = [
    "basophil",
    "eosinophil",
    "erythroblast",
    "lymphocyte",
    "monocyte",
    "platelet",
]
MAX_ZIP_BYTES = 50 * 1024 * 1024
MAX_UNCOMPRESSED_BYTES = 150 * 1024 * 1024
MAX_ARCHIVE_FILES = 25000

DEFAULT_PROJECTS: Dict[str, Dict[str, Any]] = {
    "blood_cell_classification": {
        "project_id": "blood_cell_classification",
        "project_name": "Blood Cell Image Classification",
        "notebook_filename": "blood-cell-cancer-detection(1).ipynb",
        "dataset_name": "Blood Cell Microscopy Images (6 Classes)",
        "problem_type": "Multiclass Image Classification (6 classes)",
        "feature_columns": ["image_rgb_224x224"],
        "target_column": "cell_class",
        "algorithms": ["EfficientNetB3 (Transfer Learning)"],
        "model_architecture": "EfficientNetB3 (224x224x3 RGB, batch_size=16, 10 epochs; excludes 'ig' and 'neutrophil')",
        "row_count_or_image_count": None,
        "expected_columns": [],
        "dataset_path": os.path.join(DATASETS_DIR, "blood_cell_images"),
        "model_artifact_path": None,
        "evaluation_status": "not_evaluated",
        "notebook_caveat": "Notebook reports ~99.58% on 870 Kaggle test images (8,694 train / 1,304 val) saved as Bloods.h5. Neither the raw image directory nor Bloods.h5 is included locally. Named Blood Cell Image Classification (does not diagnose cancer/leukemia).",
        "missing_requirements": "Upload a ZIP archive of class-labeled image folders (.jpg/.png) or provide Bloods.h5.",
        "reproducible_pipeline_available": False,
        "evaluation_verified": False,
        "latest_results": None,
    },
    "obesity_classification": {
        "project_id": "obesity_classification",
        "project_name": "Obesity Level Classification",
        "notebook_filename": "obesity-level-classification-with-99-accuracy(1).ipynb",
        "dataset_name": "ObesityDataSet_raw_and_data_sinthetic.csv",
        "problem_type": "Multiclass Tabular Classification (7 obesity levels)",
        "feature_columns": [
            "Gender", "Age", "Height", "Weight", "family_history_with_overweight",
            "FAVC", "FCVC", "NCP", "CAEC", "SMOKE", "CH2O", "SCC", "FAF", "TUE",
            "CALC", "MTRANS",
        ],
        "target_column": "NObeyesdad",
        "algorithms": ["logistic_regression", "knn", "decision_tree", "random_forest", "svm_rbf"],
        "model_architecture": "Scikit-learn ColumnTransformer Pipeline (Median/Mode Imputer + StandardScaler + OneHotEncoder)",
        "row_count_or_image_count": None,
        "expected_columns": ["Gender", "Age", "Height", "Weight", "NObeyesdad"],
        "dataset_path": os.path.join(DATASETS_DIR, "obesity_classification.csv"),
        "model_artifact_path": None,
        "evaluation_status": "not_evaluated",
        "notebook_caveat": "Notebook reports ~99.72% Random Forest accuracy, but some notebook cells evaluate on the full dataset rather than an isolated held-out test split. Reproducible pipeline here enforces stratified train/test split + training-fold preprocessing.",
        "missing_requirements": "Upload ObesityDataSet_raw_and_data_sinthetic.csv (2,111 rows, 17 columns, target NObeyesdad).",
        "reproducible_pipeline_available": True,
        "evaluation_verified": False,
        "latest_results": None,
    },
    "pima_diabetes": {
        "project_id": "pima_diabetes",
        "project_name": "PIMA Indians Diabetes",
        "notebook_filename": "pima-indians-diabetes(1).ipynb",
        "dataset_name": "pima_diabetes_clean.csv / diabetes.csv",
        "problem_type": "Binary Tabular Classification (Outcome 0/1)",
        "feature_columns": [
            "Pregnancies", "Glucose", "BloodPressure", "SkinThickness",
            "Insulin", "BMI", "DiabetesPedigreeFunction", "Age",
        ],
        "target_column": "Outcome",
        "algorithms": ["logistic_regression", "random_forest", "decision_tree", "svm_rbf", "knn"],
        "model_architecture": "Scikit-learn Pipeline (Zero-masked Median Imputer + StandardScaler fitted strictly on training folds)",
        "row_count_or_image_count": 768,
        "expected_columns": ["Pregnancies", "Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI", "DiabetesPedigreeFunction", "Age", "Outcome"],
        "dataset_path": os.path.join(PROJECT_ROOT, "data", "processed", "pima_diabetes_clean.csv"),
        "model_artifact_path": None,
        "evaluation_status": "ready_for_experiment",
        "notebook_caveat": "Notebook performs target-group median imputation before train/test split (target leakage risk). Reproducible pipeline here masks zero-coded missing values (Glucose, BloodPressure, SkinThickness, Insulin, BMI) and fits imputation/scaling strictly inside training folds, preserving the existing production PIMA model.",
        "missing_requirements": None,
        "reproducible_pipeline_available": True,
        "evaluation_verified": False,
        "latest_results": None,
    },
}


def _ensure_dirs() -> None:
    os.makedirs(NOTEBOOKS_DIR, exist_ok=True)
    os.makedirs(DATASETS_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(METADATA_PATH), exist_ok=True)
    for pid in DEFAULT_PROJECTS:
        os.makedirs(os.path.join(EXPERIMENTS_USER_DIR, pid), exist_ok=True)


def _load_metadata() -> Dict[str, Dict[str, Any]]:
    _ensure_dirs()
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    if os.path.exists(METADATA_PATH):
        try:
            with open(METADATA_PATH, "r", encoding="utf-8") as f:
                saved = json.load(f)
        except Exception:
            saved = {}
    else:
        saved = {}

    merged: Dict[str, Dict[str, Any]] = {}
    for pid, base in DEFAULT_PROJECTS.items():
        entry = {**base, **saved.get(pid, {})}
        entry.setdefault("created_at", now)
        entry.setdefault("updated_at", now)
        merged[pid] = _refresh_availability_flags(entry)

    _save_metadata(merged)
    return merged


def _save_metadata(data: Dict[str, Dict[str, Any]]) -> None:
    _ensure_dirs()
    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def _refresh_availability_flags(entry: Dict[str, Any]) -> Dict[str, Any]:
    nb_path = os.path.join(NOTEBOOKS_DIR, entry["notebook_filename"])
    entry["notebook_available"] = os.path.exists(nb_path)

    ds_path = entry.get("dataset_path")
    if entry["project_id"] == "blood_cell_classification":
        has_imgs = False
        img_count = 0
        if ds_path and os.path.isdir(ds_path):
            for _, _, files in os.walk(ds_path):
                img_count += sum(1 for fn in files if os.path.splitext(fn)[1].lower() in ALLOWED_IMAGE_EXTS)
            has_imgs = img_count > 0
        entry["raw_dataset_available"] = has_imgs
        entry["row_count_or_image_count"] = img_count if has_imgs else None
    else:
        has_csv = bool(ds_path and os.path.isfile(ds_path))
        entry["raw_dataset_available"] = has_csv
        if has_csv and entry.get("row_count_or_image_count") is None:
            try:
                entry["row_count_or_image_count"] = int(len(pd.read_csv(ds_path)))
            except Exception:
                pass

    art_path = entry.get("model_artifact_path")
    entry["trained_model_available"] = bool(art_path and os.path.exists(art_path))
    if not entry["raw_dataset_available"]:
        entry["status"] = "notebook_available_dataset_missing" if entry["notebook_available"] else "missing"
    elif entry.get("evaluation_verified"):
        entry["status"] = "evaluated_candidate_ready"
    else:
        entry["status"] = "dataset_available_ready"
    return entry


def list_user_ml_projects() -> List[Dict[str, Any]]:
    meta = _load_metadata()
    return [meta[k] for k in ("blood_cell_classification", "obesity_classification", "pima_diabetes")]


def get_user_ml_project(project_id: str) -> Dict[str, Any]:
    meta = _load_metadata()
    if project_id not in meta:
        raise ValueError(f"Unknown user ML project '{project_id}'.")
    return meta[project_id]


def upload_project_csv(project_id: str, filename: str, csv_content: str) -> Dict[str, Any]:
    """Validate and store a CSV dataset for obesity_classification or pima_diabetes."""
    if project_id not in ("obesity_classification", "pima_diabetes"):
        raise ValueError("CSV upload is only supported for tabular projects (obesity_classification, pima_diabetes).")
    if not (filename or "").lower().endswith(".csv"):
        raise ValueError("Only .csv files are allowed.")
    raw_bytes = (csv_content or "").encode("utf-8")
    if not raw_bytes or len(raw_bytes) > 15 * 1024 * 1024:
        raise ValueError("CSV must be non-empty and under 15 MB.")

    df = pd.read_csv(io.BytesIO(raw_bytes))
    meta = _load_metadata()
    entry = meta[project_id]
    missing_cols = [c for c in entry["expected_columns"] if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing expected columns: {', '.join(missing_cols)}")
    if len(df) < 30:
        raise ValueError("Dataset must contain at least 30 rows.")

    dest = os.path.join(DATASETS_DIR, f"{project_id}.csv")
    with open(dest, "wb") as f:
        f.write(raw_bytes)

    entry["dataset_path"] = dest
    entry["row_count_or_image_count"] = int(len(df))
    entry["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    meta[project_id] = _refresh_availability_flags(entry)
    _save_metadata(meta)
    return meta[project_id]


def _blood_cell_user_dir(user_id: int) -> str:
    return os.path.join(DATASETS_DIR, "blood_cell_images", f"user_{int(user_id)}")


def get_blood_cell_validation_summary(user_id: int) -> Dict[str, Any]:
    """Return user-scoped blood-cell dataset validation summary and real sample thumbnails (no paths)."""
    udir = _blood_cell_user_dir(user_id)
    summary_path = os.path.join(udir, "validation_summary.json")
    if not os.path.exists(summary_path):
        return {
            "uploaded": False,
            "validation_status": "not_uploaded",
            "total_image_count": 0,
            "class_counts": {},
            "supported_formats": [],
            "invalid_image_count": 0,
            "duplicate_image_count": 0,
            "missing_classes": EXPECTED_BLOOD_CLASSES,
            "unexpected_classes": [],
            "directory_structure": [],
            "sample_previews": [],
        }

    with open(summary_path, "r", encoding="utf-8") as f:
        summary = json.load(f)

    previews: List[Dict[str, str]] = []
    for cls in EXPECTED_BLOOD_CLASSES:
        cls_dir = os.path.join(udir, cls)
        if not os.path.isdir(cls_dir):
            continue
        files = sorted(fn for fn in os.listdir(cls_dir) if os.path.splitext(fn)[1].lower() in ALLOWED_IMAGE_EXTS)
        if files:
            sample_path = os.path.join(cls_dir, files[0])
            try:
                with Image.open(sample_path) as im:
                    im = im.convert("RGB")
                    im.thumbnail((160, 160))
                    buf = io.BytesIO()
                    im.save(buf, format="JPEG", quality=80)
                    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                    previews.append({"class_name": cls, "filename": files[0], "data_uri": f"data:image/jpeg;base64,{b64}"})
            except Exception:
                pass
    summary["sample_previews"] = previews
    return summary


def upload_project_image_zip(
    project_id: str,
    filename: str,
    raw_bytes: bytes,
    user_id: int = 0,
) -> Dict[str, Any]:
    """Safely validate and extract a user-scoped 6-class blood-cell image ZIP archive."""
    if project_id != "blood_cell_classification":
        raise ValueError("ZIP image upload is only supported for blood_cell_classification.")
    if not (filename or "").lower().endswith(".zip"):
        raise ValueError("Only .zip archives are supported.")
    if not raw_bytes or len(raw_bytes) > MAX_ZIP_BYTES:
        raise ValueError("ZIP archive must be non-empty and under 50 MB.")
    if int(user_id) <= 0:
        raise ValueError("Authenticated user_id is required.")

    try:
        zf_ctx = zipfile.ZipFile(io.BytesIO(raw_bytes))
    except zipfile.BadZipFile:
        raise ValueError("Corrupt or invalid ZIP archive.")

    udir = _blood_cell_user_dir(user_id)
    staging_dir = os.path.join(DATASETS_DIR, "blood_cell_images", f"_staging_{int(user_id)}_{uuid.uuid4().hex[:6]}")

    class_counts: Dict[str, int] = {c: 0 for c in EXPECTED_BLOOD_CLASSES}
    found_classes = set()
    formats_found = set()
    invalid_image_count = 0
    duplicate_image_count = 0
    seen_hashes = set()
    total_valid = 0

    try:
        with zf_ctx as zf:
            infos = [i for i in zf.infolist() if not i.is_dir()]
            if not infos:
                raise ValueError("ZIP archive is empty.")
            if len(infos) > MAX_ARCHIVE_FILES:
                raise ValueError(f"ZIP archive exceeds maximum file count ({MAX_ARCHIVE_FILES}).")
            total_uncompressed = sum(max(0, int(i.file_size)) for i in infos)
            if total_uncompressed > MAX_UNCOMPRESSED_BYTES:
                raise ValueError("ZIP archive exceeds uncompressed size limit (150 MB) — potential ZIP bomb rejected.")

            # Pass 1: Validate paths, extensions, and class folders before extracting
            valid_entries = []
            for info in infos:
                raw_name = info.filename.replace("\\", "/")
                if raw_name.startswith("__MACOSX/") or os.path.basename(raw_name).startswith("."):
                    continue
                norm = os.path.normpath(raw_name)
                if os.path.isabs(norm) or ":" in norm or norm.startswith("..") or ".." in norm.split(os.sep):
                    raise ValueError(f"Unsafe archive path detected: {info.filename}")

                ext = os.path.splitext(norm)[1].lower()
                if ext in UNSAFE_EXTS:
                    raise ValueError(f"Rejected unsafe executable/script file in archive: {info.filename}")
                if ext not in ALLOWED_IMAGE_EXTS:
                    raise ValueError(f"Unsupported file format '{ext}' in archive. Allowed: {', '.join(sorted(ALLOWED_IMAGE_EXTS))}.")

                parts = [p for p in raw_name.split("/") if p]
                if len(parts) < 2:
                    raise ValueError(f"Images must be inside one of the 6 class folders: {info.filename}")
                cls_name = parts[-2].strip().lower()
                found_classes.add(cls_name)
                valid_entries.append((info, cls_name, os.path.basename(raw_name), ext))

            unexpected_classes = sorted(c for c in found_classes if c not in EXPECTED_BLOOD_CLASSES)
            if unexpected_classes:
                raise ValueError(f"Unexpected class folder(s): {', '.join(unexpected_classes)}. Expected only: {', '.join(EXPECTED_BLOOD_CLASSES)}.")
            missing_classes = [c for c in EXPECTED_BLOOD_CLASSES if c not in found_classes]
            if missing_classes:
                raise ValueError(f"Missing required class folder(s): {', '.join(missing_classes)}.")

            # Pass 2: Verify image readability & deduplicate by SHA-256 without loading all images into RAM
            os.makedirs(staging_dir, exist_ok=True)
            for c in EXPECTED_BLOOD_CLASSES:
                os.makedirs(os.path.join(staging_dir, c), exist_ok=True)

            for idx, (info, cls_name, base_name, ext) in enumerate(valid_entries):
                with zf.open(info) as src:
                    img_bytes = src.read()
                try:
                    with Image.open(io.BytesIO(img_bytes)) as im:
                        im.verify()
                except Exception:
                    invalid_image_count += 1
                    continue

                digest = hashlib.sha256(img_bytes).hexdigest()
                if digest in seen_hashes:
                    duplicate_image_count += 1
                    continue
                seen_hashes.add(digest)

                safe_file = f"{digest[:12]}_{os.path.basename(base_name)}"
                dest_file = os.path.abspath(os.path.join(staging_dir, cls_name, safe_file))
                if not dest_file.startswith(os.path.abspath(staging_dir)):
                    raise ValueError("Archive path traversal blocked.")
                with open(dest_file, "wb") as dst:
                    dst.write(img_bytes)

                class_counts[cls_name] += 1
                formats_found.add(ext.lstrip(".").upper())
                total_valid += 1

        if total_valid == 0:
            raise ValueError("No readable valid images found in archive after verification.")
        empty_classes = [c for c, cnt in class_counts.items() if cnt == 0]
        if empty_classes:
            raise ValueError(f"Class folder(s) contain zero readable images: {', '.join(empty_classes)}.")

        if os.path.exists(udir):
            shutil.rmtree(udir)
        shutil.move(staging_dir, udir)
    except Exception:
        if os.path.exists(staging_dir):
            shutil.rmtree(staging_dir, ignore_errors=True)
        raise

    validation_summary = {
        "uploaded": True,
        "validation_status": "valid_with_warnings" if (invalid_image_count or duplicate_image_count) else "valid",
        "total_image_count": total_valid,
        "class_counts": class_counts,
        "supported_formats": sorted(formats_found),
        "invalid_image_count": invalid_image_count,
        "duplicate_image_count": duplicate_image_count,
        "missing_classes": [],
        "unexpected_classes": [],
        "directory_structure": [f"{c}/ ({class_counts[c]} images)" for c in EXPECTED_BLOOD_CLASSES],
        "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    with open(os.path.join(udir, "validation_summary.json"), "w", encoding="utf-8") as f:
        json.dump(validation_summary, f, indent=2)

    meta = _load_metadata()
    entry = meta[project_id]
    entry["dataset_path"] = udir
    entry["row_count_or_image_count"] = total_valid
    entry["updated_at"] = validation_summary["updated_at"]
    meta[project_id] = _refresh_availability_flags(entry)
    _save_metadata(meta)
    return get_blood_cell_validation_summary(user_id)


def _build_clf(algo_key: str, random_state: int):
    if algo_key == "logistic_regression":
        return LogisticRegression(max_iter=1500, random_state=random_state)
    if algo_key == "random_forest":
        return RandomForestClassifier(n_estimators=150, random_state=random_state)
    if algo_key == "decision_tree":
        return DecisionTreeClassifier(max_depth=6, random_state=random_state)
    if algo_key == "svm_rbf":
        return SVC(kernel="rbf", probability=True, random_state=random_state)
    if algo_key == "knn":
        return KNeighborsClassifier(n_neighbors=7)
    if algo_key == "gradient_boosting":
        return GradientBoostingClassifier(random_state=random_state)
    raise ValueError(f"Unsupported algorithm '{algo_key}'.")


def run_project_experiment(
    project_id: str,
    algorithms: List[str],
    test_size: float = 0.20,
    cv_folds: int = 5,
    random_state: int = 42,
) -> Dict[str, Any]:
    """
    Run a leakage-free train/test + StratifiedKFold experiment for obesity_classification
    or pima_diabetes, saving candidate model artifacts strictly under experiments/user_projects/.
    """
    if project_id not in ("obesity_classification", "pima_diabetes"):
        raise ValueError(
            "Reproducible Scikit-learn training is available for tabular projects (obesity_classification, pima_diabetes). "
            "Blood Cell Image Classification requires TensorFlow/EfficientNetB3 offline training."
        )

    meta = _load_metadata()
    entry = meta[project_id]
    if not entry["raw_dataset_available"]:
        raise FileNotFoundError(f"Raw dataset is missing for '{project_id}'. Upload the CSV first.")

    df = pd.read_csv(entry["dataset_path"])
    target_col = entry["target_column"]
    feature_cols = [c for c in entry["feature_columns"] if c in df.columns]
    df = df.dropna(subset=[target_col]).copy()
    X = df[feature_cols].copy()

    # Mask zero-coded missing values in PIMA inside Pipeline (never pre-imputed by target)
    if project_id == "pima_diabetes":
        for zcol in ("Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"):
            if zcol in X.columns:
                X[zcol] = X[zcol].replace(0, np.nan)

    le = LabelEncoder()
    y = le.fit_transform(df[target_col].astype(str))
    is_binary = len(le.classes_) == 2
    avg_mode = "binary" if is_binary else "weighted"

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, stratify=y, random_state=random_state
    )

    num_cols = X_train.select_dtypes(include=["number", "bool"]).columns.tolist()
    cat_cols = [c for c in X_train.columns if c not in num_cols]
    transformers = []
    if num_cols:
        transformers.append(("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num_cols))
    if cat_cols:
        transformers.append(("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")), ("ohe", OneHotEncoder(handle_unknown="ignore"))]), cat_cols))
    pre = ColumnTransformer(transformers)

    skf = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=random_state)
    results = []
    best_f1 = -1.0
    best_pipe = None
    best_algo = None

    for algo in algorithms:
        pipe = Pipeline([("pre", pre), ("clf", _build_clf(algo, random_state))])
        cv_scores = cross_val_score(pipe, X_train, y_train, cv=skf, scoring="f1_weighted")
        pipe.fit(X_train, y_train)
        y_pred = pipe.predict(X_test)
        acc = float(accuracy_score(y_test, y_pred))
        prec = float(precision_score(y_test, y_pred, average=avg_mode, zero_division=0))
        rec = float(recall_score(y_test, y_pred, average=avg_mode, zero_division=0))
        f1 = float(f1_score(y_test, y_pred, average=avg_mode, zero_division=0))
        cm = confusion_matrix(y_test, y_pred).tolist()
        results.append({
            "algorithm": algo,
            "cv_f1_mean": round(float(cv_scores.mean()), 4),
            "cv_f1_std": round(float(cv_scores.std()), 4),
            "test_accuracy": round(acc, 4),
            "test_precision": round(prec, 4),
            "test_recall": round(rec, 4),
            "test_f1": round(f1, 4),
            "confusion_matrix": cm,
        })
        if f1 > best_f1:
            best_f1 = f1
            best_pipe = pipe
            best_algo = algo

    art_dir = os.path.join(EXPERIMENTS_USER_DIR, project_id)
    os.makedirs(art_dir, exist_ok=True)
    art_path = os.path.join(art_dir, f"candidate_{best_algo}_{uuid.uuid4().hex[:6]}.joblib")
    joblib.dump({"pipeline": best_pipe, "classes": le.classes_.tolist(), "features": feature_cols}, art_path)

    entry["model_artifact_path"] = art_path
    entry["evaluation_verified"] = True
    entry["evaluation_status"] = "evaluated_candidate_isolated"
    entry["latest_results"] = {
        "best_algorithm": best_algo,
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "classes": le.classes_.tolist(),
        "results": results,
    }
    entry["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    meta[project_id] = _refresh_availability_flags(entry)
    _save_metadata(meta)
    return meta[project_id]
