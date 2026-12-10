"""
Blood Cell 8-Class Image Classification Inference Service (Task 10 Phase 6).
Loads the isolated candidate model artifact and applies identical 64x64 RGB
feature extraction for authenticated inference. Never modifies production models/.
"""

import io
import json
import os
from typing import Any, Dict, List, Optional

import joblib
import numpy as np
from PIL import Image

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PRIMARY_EXP_DIR = os.path.join(PROJECT_ROOT, "experiments", "user_projects", "blood_cell_classification")
DATA_EXP_DIR = os.path.join(PROJECT_ROOT, "data", "user_ml_projects", "experiments", "blood_cell_classification")

ALLOWED_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp"}
MAX_IMAGE_BYTES = 10 * 1024 * 1024
ACADEMIC_DISCLAIMER = (
    "This academic AI model is designed for educational and research purposes only. "
    "It is not a substitute for professional medical diagnosis."
)


def _resolve_artifact_dir() -> str:
    if os.path.exists(os.path.join(PRIMARY_EXP_DIR, "candidate_model.joblib")):
        return PRIMARY_EXP_DIR
    return DATA_EXP_DIR


def extract_64x64_features_from_image(im: Image.Image) -> np.ndarray:
    """Identical stateless 278-dim feature extraction used during training on 64x64 RGB images."""
    rgb_im = im.convert("RGB").resize((64, 64), Image.BILINEAR)
    hsv_im = rgb_im.convert("HSV")
    rgb = np.asarray(rgb_im, dtype=np.float32) / 255.0
    hsv = np.asarray(hsv_im, dtype=np.float32) / 255.0

    feats: List[np.ndarray] = []
    for arr in (rgb, hsv):
        for ch in range(3):
            hist, _ = np.histogram(arr[:, :, ch], bins=16, range=(0.0, 1.0))
            feats.append(hist.astype(np.float32) / (64.0 * 64.0))

    for r in range(4):
        for c in range(4):
            patch = rgb[r * 16 : (r + 1) * 16, c * 16 : (c + 1) * 16, :]
            feats.append(patch.mean(axis=(0, 1)))
            feats.append(patch.std(axis=(0, 1)))

    center = rgb[16:48, 16:48, :]
    feats.append(center.mean(axis=(0, 1)))
    feats.append(center.std(axis=(0, 1)))

    gray = rgb.mean(axis=2)
    feats.append(gray.reshape(8, 8, 8, 8).mean(axis=(1, 3)).ravel())

    gx = np.abs(np.diff(gray, axis=1, prepend=gray[:, :1]))
    gy = np.abs(np.diff(gray, axis=0, prepend=gray[:1, :]))
    grad_mag = np.sqrt(gx * gx + gy * gy)
    feats.append(grad_mag.reshape(4, 16, 4, 16).mean(axis=(1, 3)).ravel())

    return np.concatenate(feats).astype(np.float32)


def get_blood_cell_model_info() -> Dict[str, Any]:
    """Return candidate model metadata and evaluation metrics if trained."""
    exp_dir = _resolve_artifact_dir()
    art_path = os.path.join(exp_dir, "candidate_model.joblib")
    eval_path = os.path.join(exp_dir, "evaluation_results.json")
    cfg_path = os.path.join(exp_dir, "training_config.json")

    if not os.path.exists(art_path):
        return {
            "model_available": False,
            "message": "Blood cell candidate model artifact is not trained yet.",
            "disclaimer": ACADEMIC_DISCLAIMER,
        }

    bundle = joblib.load(art_path)
    eval_data: Dict[str, Any] = {}
    cfg_data: Dict[str, Any] = {}
    if os.path.exists(eval_path):
        with open(eval_path, "r", encoding="utf-8") as f:
            eval_data = json.load(f)
    if os.path.exists(cfg_path):
        with open(cfg_path, "r", encoding="utf-8") as f:
            cfg_data = json.load(f)

    return {
        "model_available": True,
        "selected_algorithm": bundle.get("selected_algorithm"),
        "classes": bundle.get("classes", []),
        "feature_dim": bundle.get("feature_dim"),
        "input_size": bundle.get("input_size", "64x64_RGB"),
        "evaluation_results": eval_data,
        "training_config": cfg_data,
        "disclaimer": ACADEMIC_DISCLAIMER,
    }


def predict_blood_cell_image(
    filename: str,
    raw_bytes: bytes,
    artifact_dir: Optional[str] = None,
) -> Dict[str, Any]:
    """Validate an uploaded image and run 8-class blood cell inference."""
    ext = os.path.splitext(os.path.basename(filename or ""))[1].lower()
    if ext not in ALLOWED_IMAGE_EXTS:
        raise ValueError(f"Unsupported image format '{ext}'. Allowed: {', '.join(sorted(ALLOWED_IMAGE_EXTS))}.")
    if not raw_bytes:
        raise ValueError("Uploaded image file is empty.")
    if len(raw_bytes) > MAX_IMAGE_BYTES:
        raise ValueError("Image exceeds maximum allowed size of 10 MB.")

    exp_dir = artifact_dir or _resolve_artifact_dir()
    art_path = os.path.join(exp_dir, "candidate_model.joblib")
    if not os.path.exists(art_path):
        raise FileNotFoundError("Candidate blood cell model artifact is missing. Run training first.")

    bundle = joblib.load(art_path)
    pipeline = bundle.get("pipeline")
    classes: List[str] = bundle.get("classes") or []
    expected_dim = bundle.get("feature_dim")
    if pipeline is None or not classes or not expected_dim:
        raise ValueError("Model preprocessing configuration or class mapping is incomplete.")

    try:
        with Image.open(io.BytesIO(raw_bytes)) as im_v:
            im_v.verify()
        with Image.open(io.BytesIO(raw_bytes)) as im:
            feats = extract_64x64_features_from_image(im).reshape(1, -1)
    except Exception:
        raise ValueError("Uploaded file is not a valid readable image.")

    if feats.shape[1] != int(expected_dim):
        raise ValueError(f"Feature dimension mismatch: expected {expected_dim}, got {feats.shape[1]}.")

    probs_arr = pipeline.predict_proba(feats)[0]
    probs_sum = float(np.sum(probs_arr))
    if probs_sum > 0:
        probs_arr = probs_arr / probs_sum

    best_idx = int(np.argmax(probs_arr))
    pred_class = classes[best_idx]
    confidence = round(float(probs_arr[best_idx]) * 100.0, 2)
    probabilities = {cls: round(float(p), 6) for cls, p in zip(classes, probs_arr)}

    return {
        "predicted_class": pred_class,
        "confidence_pct": confidence,
        "probabilities": probabilities,
        "probability_sum": round(float(sum(probabilities.values())), 6),
        "selected_algorithm": bundle.get("selected_algorithm"),
        "input_size": bundle.get("input_size", "64x64_RGB"),
        "disclaimer": ACADEMIC_DISCLAIMER,
    }
