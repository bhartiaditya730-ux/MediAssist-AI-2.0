"""
Blood Cell Model Comparison & Metadata Service (Task 19).
Compares the preserved MLP baseline against PyTorch Custom CNN, ResNet18, and EfficientNet-B0.
"""

import json
import os
from typing import Any, Dict, List

from backend.services.blood_cell_cnn_service import ADV_EXP_DIR, BLOOD_CELL_CLASSES
from backend.services.blood_cell_inference_service import (
    get_blood_cell_model_info,
    predict_blood_cell_image,
)
from backend.services.blood_cell_cnn_service import predict_with_custom_cnn
from backend.services.blood_cell_resnet_service import predict_with_transfer_model

MODEL_CATALOG = [
    {"model_id": "mlp_baseline", "title": "Existing MLP Baseline (64x64 Handcrafted)", "gradcam_supported": False},
    {"model_id": "custom_cnn", "title": "PyTorch Custom CNN (128x128 RGB)", "gradcam_supported": True},
    {"model_id": "resnet18", "title": "ResNet18 Transfer Learning (224x224 RGB)", "gradcam_supported": True},
    {"model_id": "efficientnet_b0", "title": "EfficientNet-B0 Transfer Learning (224x224 RGB)", "gradcam_supported": True},
]


def _ckpt_exists(model_id: str) -> bool:
    if model_id == "mlp_baseline":
        return bool(get_blood_cell_model_info().get("model_available"))
    return os.path.exists(os.path.join(ADV_EXP_DIR, "checkpoints", model_id, "best_model.pt"))


def list_advanced_blood_cell_models() -> List[Dict[str, Any]]:
    return [
        {
            **m,
            "available": _ckpt_exists(m["model_id"]),
            "classes": BLOOD_CELL_CLASSES,
            "candidate_status": "candidate_isolated",
        }
        for m in MODEL_CATALOG
    ]


def get_advanced_model_info(model_id: str) -> Dict[str, Any]:
    if model_id not in {m["model_id"] for m in MODEL_CATALOG}:
        raise ValueError(f"Unknown blood cell model_id '{model_id}'.")
    if model_id == "mlp_baseline":
        return get_blood_cell_model_info()

    cfg_path = os.path.join(ADV_EXP_DIR, "configs", f"{model_id}_config.json")
    eval_path = os.path.join(ADV_EXP_DIR, "metrics", f"{model_id}_eval.json")
    if not _ckpt_exists(model_id):
        raise FileNotFoundError(f"Checkpoint for '{model_id}' is not trained yet.")

    cfg, ev = {}, {}
    if os.path.exists(cfg_path):
        with open(cfg_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    if os.path.exists(eval_path):
        with open(eval_path, "r", encoding="utf-8") as f:
            ev = json.load(f)
    return {
        "model_id": model_id,
        "available": True,
        "gradcam_supported": True,
        "config": cfg,
        "evaluation": ev,
        "classes": BLOOD_CELL_CLASSES,
        "candidate_status": "candidate_isolated",
    }


def predict_blood_cell_with_model(model_id: str, filename: str, raw_bytes: bytes) -> Dict[str, Any]:
    if model_id == "mlp_baseline":
        res = predict_blood_cell_image(filename, raw_bytes)
        res["model_id"] = "mlp_baseline"
        res["model_name"] = "Scikit-learn MLP Baseline"
        if "confidence" not in res:
            res["confidence"] = round(float(max(res["probabilities"].values())), 6)
        return res
    if model_id == "custom_cnn":
        return predict_with_custom_cnn(filename, raw_bytes)
    if model_id in ("resnet18", "efficientnet_b0"):
        return predict_with_transfer_model(model_id, filename, raw_bytes)
    raise ValueError(f"Unsupported blood cell model_id '{model_id}'.")


def get_blood_cell_comparison_report() -> Dict[str, Any]:
    cmp_path = os.path.join(ADV_EXP_DIR, "metrics", "comparison_summary.json")
    if not os.path.exists(cmp_path):
        raise FileNotFoundError("Advanced blood cell comparison metrics have not been generated yet.")
    with open(cmp_path, "r", encoding="utf-8") as f:
        return json.load(f)
