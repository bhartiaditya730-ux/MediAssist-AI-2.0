"""
Custom PyTorch CNN Architecture & Inference Service for 8-Class Blood Cell Classification.
Candidate artifacts are isolated under experiments/user_projects/advanced_blood_cell_classification/.
"""

import io
import json
import os
from typing import Any, Dict, List
import torch
import torch.nn as nn
from PIL import Image
from torchvision import transforms

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ADV_EXP_DIR = os.path.join(PROJECT_ROOT, "experiments", "user_projects", "advanced_blood_cell_classification")
CNN_CKPT_PATH = os.path.join(ADV_EXP_DIR, "checkpoints", "custom_cnn", "best_model.pt")
CNN_CFG_PATH = os.path.join(ADV_EXP_DIR, "configs", "custom_cnn_config.json")

BLOOD_CELL_CLASSES = [
    "basophil",
    "eosinophil",
    "erythroblast",
    "ig",
    "lymphocyte",
    "monocyte",
    "neutrophil",
    "platelet",
]

ALLOWED_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp"}
MAX_IMAGE_BYTES = 10 * 1024 * 1024
ACADEMIC_DISCLAIMER = (
    "Academic Research Prototype: This blood-cell image classification model is for "
    "educational and research purposes only. It is not a cancer diagnosis system or a "
    "clinically validated diagnostic tool."
)


class BloodCellCustomCNN(nn.Module):
    """4-block Convolutional Neural Network with BatchNorm, ReLU, MaxPool, and Dropout."""

    def __init__(self, num_classes: int = 8, dropout: float = 0.3) -> None:
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Conv2d(128, 256, kernel_size=3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((1, 1)),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Dropout(p=dropout),
            nn.Linear(256, 128),
            nn.ReLU(inplace=True),
            nn.Dropout(p=dropout),
            nn.Linear(128, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.features(x)
        return self.classifier(x)


def get_cnn_eval_transform(img_size: int = 128) -> transforms.Compose:
    return transforms.Compose([
        transforms.Resize((img_size, img_size)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5]),
    ])


_CNN_CACHE: Dict[str, Any] = {}


def load_custom_cnn_model() -> BloodCellCustomCNN:
    if "model" in _CNN_CACHE:
        return _CNN_CACHE["model"]
    if not os.path.exists(CNN_CKPT_PATH):
        raise FileNotFoundError("Custom CNN checkpoint is not available.")
    model = BloodCellCustomCNN(num_classes=len(BLOOD_CELL_CLASSES))
    model.load_state_dict(torch.load(CNN_CKPT_PATH, map_location=torch.device("cpu"), weights_only=True))
    model.eval()
    _CNN_CACHE["model"] = model
    return model


def validate_and_open_image(filename: str, raw_bytes: bytes) -> Image.Image:
    ext = os.path.splitext(filename or "")[1].lower()
    if ext not in ALLOWED_IMAGE_EXTS:
        raise ValueError(f"Unsupported image format '{ext}'. Allowed: {', '.join(sorted(ALLOWED_IMAGE_EXTS))}.")
    if not raw_bytes or len(raw_bytes) > MAX_IMAGE_BYTES:
        raise ValueError(f"Image size must be between 1 byte and {MAX_IMAGE_BYTES // (1024 * 1024)} MB.")
    try:
        im = Image.open(io.BytesIO(raw_bytes))
        im.verify()
        im = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
        return im
    except Exception:
        raise ValueError("Uploaded file is corrupted or not a valid image.")


def predict_with_custom_cnn(filename: str, raw_bytes: bytes) -> Dict[str, Any]:
    im = validate_and_open_image(filename, raw_bytes)
    model = load_custom_cnn_model()
    img_size = 64
    if os.path.exists(CNN_CFG_PATH):
        with open(CNN_CFG_PATH, "r", encoding="utf-8") as f:
            img_size = int(json.load(f).get("image_size", 64))
    x = get_cnn_eval_transform(img_size)(im).unsqueeze(0)
    with torch.inference_mode():
        logits = model(x)
        probs = torch.softmax(logits, dim=1).squeeze(0).cpu().tolist()
    pred_idx = int(max(range(len(probs)), key=lambda i: probs[i]))
    return {
        "model_id": "custom_cnn",
        "model_name": "PyTorch Custom CNN (4-Block)",
        "predicted_class": BLOOD_CELL_CLASSES[pred_idx],
        "confidence": round(float(probs[pred_idx]), 6),
        "probabilities": {BLOOD_CELL_CLASSES[i]: round(float(probs[i]), 6) for i in range(len(BLOOD_CELL_CLASSES))},
        "candidate_status": "candidate_isolated",
        "disclaimer": ACADEMIC_DISCLAIMER,
    }
