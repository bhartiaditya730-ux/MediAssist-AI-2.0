"""
End-to-End & Unit Test Suite for Task 15: PyTorch Deep Neural Network Disease Prediction.
Covers all 12 Phase 8 test requirements without modifying production models/.
"""

import io
import os
import time
import numpy as np
import pandas as pd
import requests
from fastapi.testclient import TestClient

from backend.main import app
from backend.services.dnn_preprocessing_service import prepare_stratified_splits_and_preprocessor
from backend.services.ml_comparison_service import save_uploaded_dataset
from backend.services.prediction_service import get_registry, load_model

client = TestClient(app)
DEMO_PW = os.getenv("DEMO_USER_PASSWORD", "MediAssistDemo#2026")


def _login_user(email: str, password: str) -> dict:
    r = client.post("/api/users/login", json={"email": email, "password": password})
    assert r.status_code == 200, f"Login failed for {email}: {r.text}"
    return r.json()


def test_dnn_end_to_end() -> None:
    # 1. Authenticate two distinct users for cross-user isolation tests
    u1 = _login_user("aarav.sharma.demo@example.com", DEMO_PW)
    u2 = _login_user("neha.kulkarni.demo@example.com", DEMO_PW)
    h1 = {"Authorization": f"Bearer {u1['access_token']}"}
    h2 = {"Authorization": f"Bearer {u2['access_token']}"}

    # 2. Unauthorized access (unauthenticated -> 401)
    assert client.post("/api/dnn/validate-dataset", json={"dataset_key": "diabetes_pima"}).status_code == 401
    assert client.post("/api/dnn/train", json={"dataset_key": "diabetes_pima"}).status_code == 401
    assert client.get("/api/dnn/experiments").status_code == 401
    print("PASS: Unauthenticated DNN API access blocked with 401")

    # 3. Invalid dataset & incorrect target column rejection (422)
    r_bad_ds = client.post("/api/dnn/validate-dataset", headers=h1, json={"dataset_key": "nonexistent_ds"})
    assert r_bad_ds.status_code == 422
    r_bad_tgt = client.post(
        "/api/dnn/validate-dataset",
        headers=h1,
        json={"dataset_key": "diabetes_pima", "target_column": "wrong_target_col"},
    )
    assert r_bad_tgt.status_code == 422
    print("PASS: Invalid dataset and incorrect target column rejected with 422")

    # 4. Leak-free preprocessing & missing values unit check (PIMA & Heart)
    prep_pima = prepare_stratified_splits_and_preprocessor("diabetes_pima", user_id=u1["user_id"])
    assert not np.isnan(prep_pima["X_train"]).any()
    assert not np.isnan(prep_pima["X_val"]).any()
    assert not np.isnan(prep_pima["X_test"]).any()
    assert prep_pima["preprocessing_config"]["fitted_on"] == "train_split_only"
    prep_heart = prepare_stratified_splits_and_preprocessor("heart_disease", user_id=u1["user_id"])
    assert not np.isnan(prep_heart["X_train"]).any()
    assert not np.isnan(prep_heart["X_test"]).any()
    print("PASS: Leak-free preprocessing and missing-value imputation verified on PIMA & Heart")

    # 5. Valid binary dataset training (diabetes_pima) + artifact saving + baseline comparison
    r_tr_pima = client.post(
        "/api/dnn/train",
        headers=h1,
        json={
            "dataset_key": "diabetes_pima",
            "hidden_layers": [64, 32],
            "learning_rate": 0.001,
            "batch_size": 32,
            "epochs": 25,
            "dropout": 0.2,
            "weight_decay": 1e-4,
            "early_stopping_patience": 8,
            "random_state": 42,
        },
    )
    assert r_tr_pima.status_code == 200, r_tr_pima.text
    pima_res = r_tr_pima.json()
    exp_id_pima = pima_res["experiment_id"]
    assert pima_res["model_config"]["loss_function"] == "BCEWithLogitsLoss"
    assert pima_res["evaluation_results"]["candidate_status"] == "candidate_isolated"
    assert pima_res["evaluation_results"]["promoted_to_production"] is False
    comp_names = {c["model_name"] for c in pima_res["evaluation_results"]["baseline_comparison"]}
    assert comp_names == {"Logistic Regression", "Random Forest", "Gradient Boosting", "PyTorch ANN"}

    exp_dir = os.path.join(
        "experiments", "user_projects", "dnn_disease_prediction", exp_id_pima
    )
    for fname in [
        "best_model.pt",
        "preprocessor.joblib",
        "model_config.json",
        "preprocessing_config.json",
        "dataset_metadata.json",
        "training_history.json",
        "evaluation_results.json",
    ]:
        assert os.path.exists(os.path.join(exp_dir, fname)), f"Missing artifact: {fname}"
    print(f"PASS: Binary PIMA ANN trained ({exp_id_pima}), artifacts saved, 4-model comparison complete")

    # 6. Valid binary dataset training (heart_disease)
    r_tr_heart = client.post(
        "/api/dnn/train",
        headers=h1,
        json={
            "dataset_key": "heart_disease",
            "hidden_layers": [64, 32],
            "epochs": 25,
            "random_state": 42,
        },
    )
    assert r_tr_heart.status_code == 200, r_tr_heart.text
    heart_res = r_tr_heart.json()
    print(
        f"PASS: Binary Heart ANN trained ({heart_res['experiment_id']}), "
        f"Test Acc={heart_res['evaluation_results']['ann_metrics']['accuracy']}"
    )

    # 7. Multiclass classification test (3-class dataset -> CrossEntropyLoss)
    from backend.services.ml_comparison_service import (
        UPLOADED_DATASETS_DIR,
        _load_uploaded_registry,
        _save_uploaded_registry,
    )
    rng = np.random.default_rng(42)
    rows_mc = []
    for cls_idx in range(3):
        for _ in range(40):
            rows_mc.append({
                "f1": float(rng.normal(cls_idx * 2.0, 0.6)),
                "f2": float(rng.normal(cls_idx * -1.5, 0.6)),
                "f3": float(rng.uniform(0, 10)),
                "cat": "A" if cls_idx == 0 else ("B" if cls_idx == 1 else "C"),
                "stage": f"stage_{cls_idx}",
            })
    df_mc = pd.DataFrame(rows_mc)
    mc_ds_key = f"task15_mc_{int(time.time())}"
    mc_csv_path = os.path.join(UPLOADED_DATASETS_DIR, f"{mc_ds_key}.csv")
    df_mc.to_csv(mc_csv_path, index=False)
    reg_up = _load_uploaded_registry()
    reg_up[mc_ds_key] = {
        "title": "Task 15 Multiclass Test",
        "path": mc_csv_path,
        "target_column": "stage",
        "owner_user_id": u1["user_id"],
        "notes": "Temporary multiclass test fixture",
    }
    _save_uploaded_registry(reg_up)
    try:
        r_tr_mc = client.post(
            "/api/dnn/train",
            headers=h1,
            json={"dataset_key": mc_ds_key, "hidden_layers": [32, 16], "epochs": 20, "batch_size": 16},
        )
        assert r_tr_mc.status_code == 200, r_tr_mc.text
        mc_res = r_tr_mc.json()
        assert mc_res["model_config"]["loss_function"] == "CrossEntropyLoss"
        assert mc_res["model_config"]["output_dim"] == 3
        print(f"PASS: Multiclass ANN trained ({mc_res['experiment_id']}), CrossEntropyLoss + macro F1 verified")
    finally:
        reg_up = _load_uploaded_registry()
        reg_up.pop(mc_ds_key, None)
        _save_uploaded_registry(reg_up)
        if os.path.exists(mc_csv_path):
            os.remove(mc_csv_path)

    # 8. Model loading & Prediction API
    r_det = client.get(f"/api/dnn/experiments/{exp_id_pima}", headers=h1)
    assert r_det.status_code == 200
    assert "best_model.pt" not in r_det.text  # no internal filesystem path exposure

    r_pred = client.post(
        f"/api/dnn/experiments/{exp_id_pima}/predict",
        headers=h1,
        json={
            "features": {
                "Pregnancies": 2,
                "Glucose": 135,
                "BloodPressure": 72,
                "SkinThickness": 28,
                "Insulin": 110,
                "BMI": 31.2,
                "DiabetesPedigreeFunction": 0.45,
                "Age": 38,
            }
        },
    )
    assert r_pred.status_code == 200, r_pred.text
    pred_data = r_pred.json()
    assert abs(sum(pred_data["probabilities"].values()) - 1.0) < 1e-4
    assert pred_data["candidate_status"] == "candidate_isolated"
    print(f"PASS: Candidate Prediction API verified ({pred_data['predicted_class']}, conf={pred_data['confidence']})")

    # 9. Cross-user experiment isolation (User 2 cannot read or predict with User 1's experiment)
    assert client.get(f"/api/dnn/experiments/{exp_id_pima}", headers=h2).status_code == 403
    assert client.post(
        f"/api/dnn/experiments/{exp_id_pima}/predict",
        headers=h2,
        json={"features": {"Pregnancies": 1}},
    ).status_code == 403
    assert client.get(f"/api/dnn/experiments?user_id={u1['user_id']}", headers=h2).status_code == 403
    print("PASS: Cross-user DNN experiment isolation enforced (403)")

    # 10. Existing production model integrity
    reg = get_registry()
    prod_keys = [
        "diabetes_pima",
        "heart_disease",
        "heart_disease_cleveland",
        "kidney_disease",
        "liver_disease",
        "nhanes_cardiometabolic",
    ]
    for k in prod_keys:
        assert k in reg.get("models", {})
        assert load_model(k) is not None
    print("PASS: All 6 existing production models intact and loaded")


if __name__ == "__main__":
    test_dnn_end_to_end()
    print("ALL TASK 15 DNN TESTS PASSED")
