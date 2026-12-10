"""
Blood Cell Image Classification — Quality, Leakage Analysis & Stratified Split Pipeline (Task 10 Phase 3).
Non-training preparation module: performs SHA-256 deduplication, image integrity/dimension checks,
class-imbalance reporting, and strictly disjoint stratified train/val/test splitting.
"""

import hashlib
import importlib.util
import os
import sys
from typing import Any, Dict, List, Tuple

from PIL import Image
from sklearn.model_selection import train_test_split

EXPECTED_CLASSES = [
    "basophil",
    "eosinophil",
    "erythroblast",
    "lymphocyte",
    "monocyte",
    "platelet",
]
ALLOWED_EXTS = {".jpg", ".jpeg", ".png", ".bmp"}


def check_tf_hardware_readiness() -> Dict[str, Any]:
    """Inspect Python/TensorFlow/Keras availability without modifying the active venv."""
    return {
        "python_version": sys.version.split()[0],
        "tensorflow_installed": importlib.util.find_spec("tensorflow") is not None,
        "keras_installed": importlib.util.find_spec("keras") is not None,
        "recommended_tf_for_py312_cpu": "tensorflow>=2.16.1 (in an isolated training venv)",
        "gpu_note": "Native Windows TensorFlow dropped CUDA GPU support after 2.10; use WSL2 Ubuntu with tensorflow[and-cuda] for RTX 2050 GPU training.",
    }


def analyze_blood_cell_dataset_quality(dataset_dir: str) -> Dict[str, Any]:
    """
    Audit a 6-class blood-cell image directory for corrupt files, SHA-256 duplicates,
    dimensions/channels, and class imbalance without loading all images into RAM.
    """
    if not dataset_dir or not os.path.isdir(dataset_dir):
        raise FileNotFoundError("Dataset directory does not exist.")

    class_counts: Dict[str, int] = {c: 0 for c in EXPECTED_CLASSES}
    corrupt_files: List[str] = []
    duplicate_files: List[str] = []
    dimensions: Dict[str, int] = {}
    modes: Dict[str, int] = {}
    seen_hashes: Dict[str, str] = {}
    unique_records: List[Dict[str, str]] = []

    for cls in EXPECTED_CLASSES:
        cls_dir = os.path.join(dataset_dir, cls)
        if not os.path.isdir(cls_dir):
            continue
        for fn in sorted(os.listdir(cls_dir)):
            if os.path.splitext(fn)[1].lower() not in ALLOWED_EXTS:
                continue
            fpath = os.path.join(cls_dir, fn)
            try:
                with open(fpath, "rb") as f:
                    raw = f.read()
                digest = hashlib.sha256(raw).hexdigest()
                with Image.open(fpath) as im:
                    im.verify()
                with Image.open(fpath) as im2:
                    dim_key = f"{im2.width}x{im2.height}"
                    dimensions[dim_key] = dimensions.get(dim_key, 0) + 1
                    modes[im2.mode] = modes.get(im2.mode, 0) + 1
            except Exception:
                corrupt_files.append(f"{cls}/{fn}")
                continue

            if digest in seen_hashes:
                duplicate_files.append(f"{cls}/{fn}")
                continue

            seen_hashes[digest] = f"{cls}/{fn}"
            class_counts[cls] += 1
            unique_records.append({"rel_path": f"{cls}/{fn}", "label": cls, "sha256": digest})

    non_zero = [v for v in class_counts.values() if v > 0]
    imbalance_ratio = round(max(non_zero) / min(non_zero), 2) if non_zero else None

    return {
        "total_unique_valid": len(unique_records),
        "class_counts": class_counts,
        "corrupt_count": len(corrupt_files),
        "duplicate_count": len(duplicate_files),
        "dimensions_observed": dimensions,
        "color_modes_observed": modes,
        "imbalance_ratio": imbalance_ratio,
        "unique_records": unique_records,
    }


def create_leakage_free_stratified_splits(
    dataset_dir: str,
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    random_state: int = 42,
) -> Dict[str, Any]:
    """
    Deduplicate by SHA-256 first, then build strictly disjoint stratified train/val/test splits.
    """
    if abs((train_ratio + val_ratio + test_ratio) - 1.0) > 1e-6:
        raise ValueError("Split ratios must sum to 1.0.")

    quality = analyze_blood_cell_dataset_quality(dataset_dir)
    records = quality["unique_records"]
    if len(records) < 30:
        raise ValueError("At least 30 unique valid images across all 6 classes are required for stratified splitting.")
    if any(quality["class_counts"][c] < 7 for c in EXPECTED_CLASSES):
        raise ValueError("Each of the 6 classes must have at least 7 unique images for stratified 70/15/15 splitting.")

    labels = [r["label"] for r in records]
    train_recs, temp_recs = train_test_split(
        records, test_size=(1.0 - train_ratio), stratify=labels, random_state=random_state
    )
    temp_labels = [r["label"] for r in temp_recs]
    rel_test = test_ratio / (val_ratio + test_ratio)
    val_recs, test_recs = train_test_split(
        temp_recs, test_size=rel_test, stratify=temp_labels, random_state=random_state
    )

    tr_h = {r["sha256"] for r in train_recs}
    va_h = {r["sha256"] for r in val_recs}
    te_h = {r["sha256"] for r in test_recs}
    assert tr_h.isdisjoint(va_h) and tr_h.isdisjoint(te_h) and va_h.isdisjoint(te_h), "Split leakage detected!"

    return {
        "random_state": random_state,
        "train_count": len(train_recs),
        "val_count": len(val_recs),
        "test_count": len(test_recs),
        "disjoint_verified": True,
        "quality_summary": {k: v for k, v in quality.items() if k != "unique_records"},
    }
