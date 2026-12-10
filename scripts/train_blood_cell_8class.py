r"""
Isolated 8-Class Blood Cell Image Classification Training & Evaluation Script (Task 10 Phase 4-5).
Extracts compact 64x64 RGB/HSV/spatial/gradient features, fits preprocessing strictly on training
data, selects the best model on validation macro-F1, and evaluates once on the untouched test split.
Saves all artifacts strictly under data/user_ml_projects/experiments/blood_cell_classification/.
"""

import json
import os
import time
from typing import Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd
from PIL import Image
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DS_DIR = os.path.join(PROJECT_ROOT, "data", "user_ml_projects", "datasets", "blood_cell_images")
EXP_DIR = os.path.join(PROJECT_ROOT, "data", "user_ml_projects", "experiments", "blood_cell_classification")
META_PATH = os.path.join(PROJECT_ROOT, "data", "user_ml_projects", "metadata", "projects.json")


def extract_64x64_features(img_path: str) -> np.ndarray:
    """Stateless per-image feature extraction from 64x64 RGB blood cell images (278 features)."""
    with Image.open(img_path) as im:
        rgb_im = im.convert("RGB").resize((64, 64), Image.BILINEAR)
        hsv_im = rgb_im.convert("HSV")
        rgb = np.asarray(rgb_im, dtype=np.float32) / 255.0
        hsv = np.asarray(hsv_im, dtype=np.float32) / 255.0

    feats: List[np.ndarray] = []
    # 1. RGB & HSV 16-bin normalized histograms (96 features)
    for arr in (rgb, hsv):
        for ch in range(3):
            hist, _ = np.histogram(arr[:, :, ch], bins=16, range=(0.0, 1.0))
            feats.append(hist.astype(np.float32) / (64.0 * 64.0))

    # 2. 4x4 spatial grid mean + std RGB (96 features)
    for r in range(4):
        for c in range(4):
            patch = rgb[r * 16 : (r + 1) * 16, c * 16 : (c + 1) * 16, :]
            feats.append(patch.mean(axis=(0, 1)))
            feats.append(patch.std(axis=(0, 1)))

    # 3. Center 32x32 crop mean + std RGB (6 features — focuses on central cell morphology)
    center = rgb[16:48, 16:48, :]
    feats.append(center.mean(axis=(0, 1)))
    feats.append(center.std(axis=(0, 1)))

    # 4. Downsampled 8x8 grayscale + gradient energy (80 features)
    gray = rgb.mean(axis=2)
    gray_8x8 = gray.reshape(8, 8, 8, 8).mean(axis=(1, 3)).ravel()
    feats.append(gray_8x8)

    gx = np.abs(np.diff(gray, axis=1, prepend=gray[:, :1]))
    gy = np.abs(np.diff(gray, axis=0, prepend=gray[:1, :]))
    grad_mag = np.sqrt(gx * gx + gy * gy)
    grad_4x4 = grad_mag.reshape(4, 16, 4, 16).mean(axis=(1, 3)).ravel()
    feats.append(grad_4x4)

    return np.concatenate(feats).astype(np.float32)


def load_split(manifest_name: str) -> Tuple[np.ndarray, np.ndarray]:
    df = pd.read_csv(os.path.join(EXP_DIR, manifest_name))
    X = np.vstack([extract_64x64_features(os.path.join(DS_DIR, rp)) for rp in df["rel_path"]])
    y = df["label_idx"].to_numpy(dtype=np.int64)
    return X, y


def main() -> None:
    t0 = time.time()
    with open(os.path.join(EXP_DIR, "class_mapping.json"), "r", encoding="utf-8") as f:
        class_mapping: Dict[str, int] = json.load(f)
    idx_to_class = [k for k, _ in sorted(class_mapping.items(), key=lambda kv: kv[1])]

    print("Extracting 64x64 features for train/val/test splits...")
    X_train, y_train = load_split("train_manifest.csv")
    X_val, y_val = load_split("val_manifest.csv")
    X_test, y_test = load_split("test_manifest.csv")
    print(f"Feature matrix shapes: train={X_train.shape}, val={X_val.shape}, test={X_test.shape}")

    candidates = {
        "logistic_regression": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=1000, C=1.0, random_state=42)),
        ]),
        "random_forest": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)),
        ]),
        "extra_trees": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", ExtraTreesClassifier(n_estimators=200, random_state=42, n_jobs=-1)),
        ]),
        "mlp_classifier": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", MLPClassifier(hidden_layer_sizes=(256, 128), max_iter=40, early_stopping=True, validation_fraction=0.1, random_state=42)),
        ]),
    }

    val_comparison = []
    best_name = None
    best_val_f1 = -1.0
    best_pipe = None

    for name, pipe in candidates.items():
        mt0 = time.time()
        pipe.fit(X_train, y_train)
        tr_pred = pipe.predict(X_train)
        va_pred = pipe.predict(X_val)

        tr_acc = float(accuracy_score(y_train, tr_pred))
        va_acc = float(accuracy_score(y_val, va_pred))
        va_f1 = float(f1_score(y_val, va_pred, average="macro", zero_division=0))
        va_prec = float(precision_score(y_val, va_pred, average="macro", zero_division=0))
        va_rec = float(recall_score(y_val, va_pred, average="macro", zero_division=0))
        elapsed = round(time.time() - mt0, 2)

        row = {
            "algorithm": name,
            "train_accuracy": round(tr_acc, 4),
            "val_accuracy": round(va_acc, 4),
            "val_macro_precision": round(va_prec, 4),
            "val_macro_recall": round(va_rec, 4),
            "val_macro_f1": round(va_f1, 4),
            "fit_seconds": elapsed,
        }
        if name == "mlp_classifier":
            mlp = pipe.named_steps["clf"]
            row["loss_curve"] = [round(float(x), 4) for x in getattr(mlp, "loss_curve_", [])]
            row["validation_scores"] = [round(float(x), 4) for x in getattr(mlp, "validation_scores_", [])]
        val_comparison.append(row)
        print(f"VAL | {name} | train_acc={tr_acc:.4f} | val_acc={va_acc:.4f} | val_macro_f1={va_f1:.4f} ({elapsed}s)")

        if va_f1 > best_val_f1:
            best_val_f1 = va_f1
            best_name = name
            best_pipe = pipe

    # Single untouched test evaluation on the validation-selected model
    te_pred = best_pipe.predict(X_test)
    test_acc = float(accuracy_score(y_test, te_pred))
    test_prec = float(precision_score(y_test, te_pred, average="macro", zero_division=0))
    test_rec = float(recall_score(y_test, te_pred, average="macro", zero_division=0))
    test_f1 = float(f1_score(y_test, te_pred, average="macro", zero_division=0))
    test_cm = confusion_matrix(y_test, te_pred).tolist()
    cls_rep_dict = classification_report(y_test, te_pred, target_names=idx_to_class, output_dict=True, zero_division=0)
    cls_rep_txt = classification_report(y_test, te_pred, target_names=idx_to_class, zero_division=0)

    art_path = os.path.join(EXP_DIR, "candidate_model.joblib")
    joblib.dump(
        {
            "pipeline": best_pipe,
            "selected_algorithm": best_name,
            "class_mapping": class_mapping,
            "classes": idx_to_class,
            "feature_dim": int(X_train.shape[1]),
            "input_size": "64x64_RGB",
        },
        art_path,
    )

    config = {
        "project_id": "blood_cell_classification",
        "dataset_resolution": "64x64 RGB (resized from 63x64/64x64)",
        "classes": idx_to_class,
        "random_state": 42,
        "split_ratios": {"train": 0.70, "val": 0.15, "test": 0.15},
        "feature_count": int(X_train.shape[1]),
        "algorithms_compared": list(candidates.keys()),
        "selection_metric": "val_macro_f1",
        "selected_algorithm": best_name,
        "total_runtime_seconds": round(time.time() - t0, 2),
    }
    eval_results = {
        "selected_algorithm": best_name,
        "train_rows": int(len(y_train)),
        "val_rows": int(len(y_val)),
        "test_rows": int(len(y_test)),
        "validation_comparison": val_comparison,
        "test_metrics": {
            "accuracy": round(test_acc, 4),
            "macro_precision": round(test_prec, 4),
            "macro_recall": round(test_rec, 4),
            "macro_f1": round(test_f1, 4),
        },
        "per_class_report": cls_rep_dict,
        "confusion_matrix": test_cm,
        "classes": idx_to_class,
    }

    with open(os.path.join(EXP_DIR, "training_config.json"), "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)
    with open(os.path.join(EXP_DIR, "evaluation_results.json"), "w", encoding="utf-8") as f:
        json.dump(eval_results, f, indent=2)
    with open(os.path.join(EXP_DIR, "classification_report.txt"), "w", encoding="utf-8") as f:
        f.write(cls_rep_txt)

    # Update project metadata cleanly
    if os.path.exists(META_PATH):
        with open(META_PATH, "r", encoding="utf-8") as f:
            meta = json.load(f)
        if "blood_cell_classification" in meta:
            b = meta["blood_cell_classification"]
            b["dataset_path"] = DS_DIR
            b["target_column"] = "cell_class (8 classes)"
            b["feature_columns"] = ["64x64_RGB_HSV_spatial_gradient_278d"]
            b["algorithms"] = list(candidates.keys())
            b["model_architecture"] = f"64x64 RGB Feature Extractor + {best_name} (8-class Scikit-learn Pipeline)"
            b["row_count_or_image_count"] = int(len(y_train) + len(y_val) + len(y_test))
            b["model_artifact_path"] = art_path
            b["reproducible_pipeline_available"] = True
            b["evaluation_verified"] = True
            b["evaluation_status"] = "evaluated_candidate_isolated"
            b["missing_requirements"] = None
            b["latest_results"] = eval_results
            b["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
            with open(META_PATH, "w", encoding="utf-8") as f:
                json.dump(meta, f, indent=2)

    print(f"\nSELECTED: {best_name} | UNTOUCHED TEST: acc={test_acc:.4f}, macro_f1={test_f1:.4f}, macro_prec={test_prec:.4f}, macro_rec={test_rec:.4f}")


if __name__ == "__main__":
    main()
