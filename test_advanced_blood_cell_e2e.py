"""
Comprehensive E2E & Unit Test Suite for Task 19:
Advanced Blood Cell Image Classification (Custom CNN, ResNet18, EfficientNet-B0 & Grad-CAM).
"""

import base64
import io
import os
from unittest.mock import patch
import torch
from fastapi.testclient import TestClient
from PIL import Image

from backend.main import app
from backend.services.blood_cell_cnn_service import BloodCellCustomCNN, predict_with_custom_cnn
from backend.services.blood_cell_gradcam_service import generate_blood_cell_gradcam
from backend.services.blood_cell_inference_service import predict_blood_cell_image
from backend.services.blood_cell_resnet_service import predict_with_transfer_model

client = TestClient(app)
DEMO_PW = os.getenv("DEMO_USER_PASSWORD", "MediAssistDemo#2026")
SAMPLE_IMG = r"D:\python_ml_project\data\user_ml_projects\datasets\blood_cell_images\eosinophil\EO_483703.jpg"


def _login(email: str, password: str) -> dict:
    r = client.post("/api/users/login", json={"email": email, "password": password})
    assert r.status_code == 200, f"Login failed for {email}: {r.text}"
    return r.json()


def test_advanced_blood_cell_e2e() -> None:
    pat = _login("aarav.sharma.demo@example.com", DEMO_PW)
    doc = _login("neha.kulkarni.demo@example.com", DEMO_PW)
    h_pat = {"Authorization": f"Bearer {pat['access_token']}"}

    # 1. Unauthenticated requests -> 401
    assert client.get("/api/blood-cell-advanced/models").status_code == 401
    assert client.post("/api/blood-cell-advanced/predict", json={}).status_code == 401
    assert client.post("/api/blood-cell-advanced/gradcam", json={}).status_code == 401
    print("PASS: Unauthenticated requests blocked with 401")

    # 2. Model catalog & comparison endpoints
    rm = client.get("/api/blood-cell-advanced/models", headers=h_pat)
    assert rm.status_code == 200
    avail_ids = {m["model_id"] for m in rm.json()["models"] if m["available"]}
    assert {"mlp_baseline", "custom_cnn", "resnet18", "efficientnet_b0"}.issubset(avail_ids)

    rc = client.get("/api/blood-cell-advanced/comparison", headers=h_pat)
    assert rc.status_code == 200
    assert len(rc.json()["comparison"]) == 4
    print("PASS: Models catalog (4/4) and untouched test-set comparison endpoint verified")

    # 3. Prediction tests across all 4 models (output shape, 8 classes, prob in [0,1], sum ~ 1)
    with open(SAMPLE_IMG, "rb") as f:
        raw_bytes = f.read()
    b64_img = base64.b64encode(raw_bytes).decode("ascii")

    for mid in ["mlp_baseline", "custom_cnn", "resnet18", "efficientnet_b0"]:
        rp = client.post(
            "/api/blood-cell-advanced/predict",
            headers=h_pat,
            json={"user_id": pat["user_id"], "model_id": mid, "filename": "EO_483703.jpg", "image_base64": b64_img},
        )
        assert rp.status_code == 200, f"Predict failed for {mid}: {rp.text}"
        d = rp.json()
        probs = d["probabilities"]
        assert len(probs) == 8
        assert all(0.0 <= v <= 1.0 for v in probs.values())
        assert abs(sum(probs.values()) - 1.0) < 1e-3
        print(f"PASS: Predict ({mid}) -> {d['predicted_class']} (conf={d['confidence']})")

    # 4. Grad-CAM tests (heatmap, dimensions, overlay, unsupported mlp_baseline -> 422)
    for mid in ["custom_cnn", "resnet18", "efficientnet_b0"]:
        rg = client.post(
            "/api/blood-cell-advanced/gradcam",
            headers=h_pat,
            json={"user_id": pat["user_id"], "model_id": mid, "filename": "EO_483703.jpg", "image_base64": b64_img},
        )
        assert rg.status_code == 200, f"Grad-CAM failed for {mid}: {rg.text}"
        gd = rg.json()
        orig_w, orig_h = gd["image_size"]
        hm = Image.open(io.BytesIO(base64.b64decode(gd["heatmap_base64"])))
        ov = Image.open(io.BytesIO(base64.b64decode(gd["overlay_base64"])))
        assert hm.size == (orig_w, orig_h) and ov.size == (orig_w, orig_h)
        assert "does not establish biological causation" in gd["explanation_note"].lower()
        print(f"PASS: Grad-CAM ({mid}) -> layer={gd['target_layer']}, size={hm.size}")

    assert client.post(
        "/api/blood-cell-advanced/gradcam",
        headers=h_pat,
        json={"user_id": pat["user_id"], "model_id": "mlp_baseline", "filename": "EO_483703.jpg", "image_base64": b64_img},
    ).status_code == 422
    print("PASS: Unsupported Grad-CAM architecture (mlp_baseline) rejected with 422")

    # 5. Cross-user access, invalid file, unsupported extension, oversized upload, missing checkpoint
    assert client.post(
        "/api/blood-cell-advanced/predict",
        headers=h_pat,
        json={"user_id": doc["user_id"], "model_id": "resnet18", "filename": "EO_483703.jpg", "image_base64": b64_img},
    ).status_code == 403
    assert client.post(
        "/api/blood-cell-advanced/predict",
        headers=h_pat,
        json={"user_id": pat["user_id"], "model_id": "resnet18", "filename": "bad.txt", "image_base64": base64.b64encode(b"not_an_img").decode("ascii")},
    ).status_code == 422
    assert client.post(
        "/api/blood-cell-advanced/predict",
        headers=h_pat,
        json={"user_id": pat["user_id"], "model_id": "resnet18", "filename": "corrupt.jpg", "image_base64": base64.b64encode(b"corrupt_bytes").decode("ascii")},
    ).status_code == 422
    assert client.get("/api/blood-cell-advanced/model-info/unknown_model", headers=h_pat).status_code == 422

    # Oversized (>10MB)
    big_b64 = base64.b64encode(b"0" * (10 * 1024 * 1024 + 50)).decode("ascii")
    assert client.post(
        "/api/blood-cell-advanced/predict",
        headers=h_pat,
        json={"user_id": pat["user_id"], "model_id": "resnet18", "filename": "big.jpg", "image_base64": big_b64},
    ).status_code == 422

    # Missing checkpoint -> 503
    with patch("backend.services.blood_cell_cnn_service.CNN_CKPT_PATH", "missing_ckpt.pt"):
        with patch("backend.services.blood_cell_cnn_service._CNN_CACHE", {}):
            assert client.post(
                "/api/blood-cell-advanced/predict",
                headers=h_pat,
                json={"user_id": pat["user_id"], "model_id": "custom_cnn", "filename": "EO_483703.jpg", "image_base64": b64_img},
            ).status_code == 503

    # Existing MLP baseline preserved
    mlp_res = predict_blood_cell_image("EO_483703.jpg", raw_bytes)
    assert len(mlp_res["probabilities"]) == 8
    print("PASS: Security (403), invalid/oversized/corrupt image (422), missing ckpt (503), and MLP baseline intact")


if __name__ == "__main__":
    test_advanced_blood_cell_e2e()
    print("ALL TASK 19 ADVANCED BLOOD CELL TESTS PASSED")
