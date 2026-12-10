"""
Transfer Learning Inference Service (ResNet18 & EfficientNet-B0) for 8-Class Blood Cell Classification.
Candidate artifacts are isolated under experiments/user_projects/advanced_blood_cell_classification/.
"""

import os
from typing import Any, Dict
import torch
import torch.nn as nn
from torchvision import models, transforms

from backend.services.blood_cell_cnn_service import (
    ACADEMIC_DISCLAIMER,
    ADV_EXP_DIR,
    BLOOD_CELL_CLASSES,
    validate_and_open_image,
)

IMAGENET_EVAL_TRANSFORM = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

_TL_CACHE: Dict[str, nn.Module] = {}


def build_resnet18_8class(pretrained: bool = False) -> nn.Module:
    weights = models.ResNet18_Weights.DEFAULT if pretrained else None
    model = models.resnet18(weights=weights)
    in_feats = model.fc.in_features
    model.fc = nn.Sequential(
        nn.Dropout(p=0.3),
        nn.Linear(in_feats, len(BLOOD_CELL_CLASSES)),
    )
    return model


def build_efficientnet_b0_8class(pretrained: bool = False) -> nn.Module:
    weights = models.EfficientNet_B0_Weights.DEFAULT if pretrained else None
    model = models.efficientnet_b0(weights=weights)
    in_feats = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.3),
        nn.Linear(in_feats, len(BLOOD_CELL_CLASSES)),
    )
    return model


def load_transfer_model(model_id: str) -> nn.Module:
    if model_id in _TL_CACHE:
        return _TL_CACHE[model_id]
    ckpt_path = os.path.join(ADV_EXP_DIR, "checkpoints", model_id, "best_model.pt")
    if not os.path.exists(ckpt_path):
        raise FileNotFoundError(f"Checkpoint for '{model_id}' is not available.")

    if model_id == "resnet18":
        model = build_resnet18_8class(pretrained=False)
    elif model_id == "efficientnet_b0":
        model = build_efficientnet_b0_8class(pretrained=False)
    else:
        raise ValueError(f"Unsupported transfer-learning model_id '{model_id}'.")

    model.load_state_dict(torch.load(ckpt_path, map_location=torch.device("cpu"), weights_only=True))
    model.eval()
    _TL_CACHE[model_id] = model
    return model


def predict_with_transfer_model(model_id: str, filename: str, raw_bytes: bytes) -> Dict[str, Any]:
    im = validate_and_open_image(filename, raw_bytes)
    model = load_transfer_model(model_id)
    x = IMAGENET_EVAL_TRANSFORM(im).unsqueeze(0)
    with torch.inference_mode():
        logits = model(x)
        probs = torch.softmax(logits, dim=1).squeeze(0).cpu().tolist()
    pred_idx = int(max(range(len(probs)), key=lambda i: probs[i]))
    nice_name = "ResNet18 Transfer Learning" if model_id == "resnet18" else "EfficientNet-B0 Transfer Learning"
    return {
        "model_id": model_id,
        "model_name": nice_name,
        "predicted_class": BLOOD_CELL_CLASSES[pred_idx],
        "confidence": round(float(probs[pred_idx]), 6),
        "probabilities": {BLOOD_CELL_CLASSES[i]: round(float(probs[i]), 6) for i in range(len(BLOOD_CELL_CLASSES))},
        "candidate_status": "candidate_isolated",
        "disclaimer": ACADEMIC_DISCLAIMER,
    }
