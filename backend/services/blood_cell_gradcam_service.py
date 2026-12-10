"""
Grad-CAM Visual Explainability Service for PyTorch Blood Cell CNN & Transfer Learning Models.
Generates class-activation heatmaps and overlays without exposing internal filesystem paths.
"""

import base64
import io
import os
from typing import Any, Dict, Optional, Tuple
import matplotlib
import numpy as np
import torch
import torch.nn as nn
from PIL import Image

from backend.services.blood_cell_cnn_service import (
    ACADEMIC_DISCLAIMER,
    BLOOD_CELL_CLASSES,
    get_cnn_eval_transform,
    load_custom_cnn_model,
    validate_and_open_image,
)
from backend.services.blood_cell_resnet_service import (
    IMAGENET_EVAL_TRANSFORM,
    load_transfer_model,
)

GRADCAM_DISCLAIMER = (
    "Grad-CAM highlights image regions that most influenced the neural network's output score "
    "for the selected class. It does not establish biological causation or clinical correctness."
)


def _get_target_layer(model_id: str, model: nn.Module) -> Tuple[nn.Module, str]:
    if model_id == "custom_cnn":
        # Last Conv2d block before AdaptiveAvgPool2d
        return model.features[12], "features[12] (Conv2d 128->256)"
    if model_id == "resnet18":
        return model.layer4[-1], "layer4[-1] (BasicBlock)"
    if model_id == "efficientnet_b0":
        return model.features[-1], "features[-1] (Conv2dNormActivation)"
    raise ValueError(f"Grad-CAM is unsupported for model architecture '{model_id}'.")


def _pil_to_base64_png(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def generate_blood_cell_gradcam(
    model_id: str,
    filename: str,
    raw_bytes: bytes,
    target_class_idx: Optional[int] = None,
) -> Dict[str, Any]:
    """Compute Grad-CAM heatmap and overlay for custom_cnn, resnet18, or efficientnet_b0."""
    if model_id not in ("custom_cnn", "resnet18", "efficientnet_b0"):
        raise ValueError(f"Grad-CAM is unsupported for '{model_id}'. Supported: custom_cnn, resnet18, efficientnet_b0.")

    orig_im = validate_and_open_image(filename, raw_bytes)
    orig_w, orig_h = orig_im.size

    if model_id == "custom_cnn":
        model = load_custom_cnn_model()
        x = get_cnn_eval_transform(64)(orig_im).unsqueeze(0)
    else:
        model = load_transfer_model(model_id)
        x = IMAGENET_EVAL_TRANSFORM(orig_im).unsqueeze(0)

    # Ensure parameters allow gradient flow during backward pass for Grad-CAM
    prev_req = [p.requires_grad for p in model.parameters()]
    for p in model.parameters():
        p.requires_grad_(True)

    target_layer, layer_desc = _get_target_layer(model_id, model)
    activations: Dict[str, torch.Tensor] = {}
    gradients: Dict[str, torch.Tensor] = {}

    def _fwd_hook(_mod: nn.Module, _inp: Any, out: torch.Tensor) -> None:
        activations["val"] = out

    def _bwd_hook(_mod: nn.Module, _grad_in: Any, grad_out: Tuple[torch.Tensor, ...]) -> None:
        gradients["val"] = grad_out[0]

    h_fwd = target_layer.register_forward_hook(_fwd_hook)
    h_bwd = target_layer.register_full_backward_hook(_bwd_hook)

    try:
        model.eval()
        model.zero_grad()
        logits = model(x)
        probs = torch.softmax(logits, dim=1).squeeze(0).detach().cpu().tolist()
        pred_idx = int(max(range(len(probs)), key=lambda i: probs[i]))
        cls_idx = pred_idx if target_class_idx is None else int(target_class_idx)
        if not (0 <= cls_idx < len(BLOOD_CELL_CLASSES)):
            raise ValueError(f"target_class_idx must be in [0, {len(BLOOD_CELL_CLASSES) - 1}].")

        score = logits[0, cls_idx]
        score.backward()

        if "val" not in activations or "val" not in gradients:
            raise RuntimeError("Grad-CAM hooks failed to capture activations or gradients.")

        act = activations["val"].detach()[0]  # (C, H, W)
        grad = gradients["val"].detach()[0]  # (C, H, W)
        weights = grad.mean(dim=(1, 2), keepdim=True)  # (C, 1, 1)
        cam = torch.relu((weights * act).sum(dim=0)).cpu().numpy()

        max_val = float(cam.max())
        if max_val > 1e-8:
            cam = cam / max_val
        else:
            cam = np.zeros_like(cam, dtype=np.float32)

        cam_uint8 = np.uint8(np.clip(cam * 255.0, 0, 255))
        cam_resized = Image.fromarray(cam_uint8).resize((orig_w, orig_h), Image.BILINEAR)
        cam_norm = np.asarray(cam_resized, dtype=np.float32) / 255.0

        cmap = matplotlib.colormaps["jet"]
        heatmap_rgba = cmap(cam_norm)
        heatmap_rgb = np.uint8(np.clip(heatmap_rgba[:, :, :3] * 255.0, 0, 255))
        heatmap_im = Image.fromarray(heatmap_rgb, mode="RGB")

        orig_arr = np.asarray(orig_im, dtype=np.float32)
        overlay_arr = np.uint8(np.clip(0.55 * orig_arr + 0.45 * heatmap_rgb.astype(np.float32), 0, 255))
        overlay_im = Image.fromarray(overlay_arr, mode="RGB")

        return {
            "model_id": model_id,
            "target_layer": layer_desc,
            "predicted_class": BLOOD_CELL_CLASSES[pred_idx],
            "explained_class": BLOOD_CELL_CLASSES[cls_idx],
            "confidence": round(float(probs[pred_idx]), 6),
            "image_size": [orig_w, orig_h],
            "original_base64": _pil_to_base64_png(orig_im),
            "heatmap_base64": _pil_to_base64_png(heatmap_im),
            "overlay_base64": _pil_to_base64_png(overlay_im),
            "explanation_note": GRADCAM_DISCLAIMER,
            "disclaimer": ACADEMIC_DISCLAIMER,
        }
    finally:
        h_fwd.remove()
        h_bwd.remove()
        for p, req in zip(model.parameters(), prev_req):
            p.requires_grad_(req)
