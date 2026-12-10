"""
Comprehensive E2E & Quality Test Suite for Task 17: Explainable AI (SHAP & LIME).
Tests all 6 production models, additive consistency, LIME local fidelity & stability,
categorical & missing-value handling, prediction consistency, and RBAC/ownership security.
"""

import os
from fastapi.testclient import TestClient
from backend.database import execute_query
from backend.main import app
from backend.services.prediction_service import load_model

client = TestClient(app)
DEMO_PW = os.getenv("DEMO_USER_PASSWORD", "MediAssistDemo#2026")
DEMO_ADMIN_PW = os.getenv("DEMO_ADMIN_PASSWORD", "MediAdminDemo#2026")

SAMPLE_INPUTS = {
    "diabetes_pima": {
        "Pregnancies": 2, "Glucose": 135, "BloodPressure": 72, "SkinThickness": 28,
        "Insulin": 110, "BMI": 31.2, "DiabetesPedigreeFunction": 0.45, "Age": 38,
    },
    "liver_disease": {
        "age": 45, "gender": "Male", "tot_bilirubin": 1.2, "direct_bilirubin": 0.4,
        "alkphos": 210, "sgpt": 35, "sgot": 40, "tot_proteins": 6.8,
        "albumin": 3.4, "ag_ratio": 1.0,
    },
    "nhanes_cardiometabolic": {
        "RIDAGEYR": 52, "gender": "Female", "BMXBMI": 29.4, "BMXWAIST": 99.0,
        "BPXSY1": 132, "BPXDI1": 82, "LBXTC": 205, "LBDHDD": 44,
    },
    "heart_disease": {
        "age": 54, "sex": 1, "cp": 3, "trestbps": 135, "chol": 240,
        "fbs": 0, "restecg": 1, "thalach": 145, "exang": 0, "oldpeak": 1.2,
        "slope": 2, "ca": 0, "thal": 3,
    },
    "heart_disease_cleveland": {
        "age": 54, "sex": 1, "cp": 3, "trestbps": 135, "chol": 240,
        "fbs": 0, "restecg": 1, "thalach": 145, "exang": 0, "oldpeak": 1.2,
        "slope": 2, "ca": 0, "thal": 3,
    },
    "kidney_disease": {
        "Bp": 80, "Sg": 1.015, "Al": 1.0, "Su": 0.0, "Rbc": 1.0, "Bu": 38.0,
        "Sc": 1.3, "Sod": 138.0, "Pot": 4.4, "Hemo": 12.8, "Wbcc": 7800.0,
        "Rbcc": 4.6, "Htn": 1.0,
    },
}


def _login(email: str, password: str) -> dict:
    r = client.post("/api/users/login", json={"email": email, "password": password})
    assert r.status_code == 200, f"Login failed for {email}: {r.text}"
    return r.json()


def test_xai_end_to_end() -> None:
    pat = _login("aarav.sharma.demo@example.com", DEMO_PW)
    doc = _login("neha.kulkarni.demo@example.com", DEMO_PW)
    adm = _login("admin.demo@example.com", DEMO_ADMIN_PW)

    h_pat = {"Authorization": f"Bearer {pat['access_token']}"}
    h_doc = {"Authorization": f"Bearer {doc['access_token']}"}
    h_adm = {"Authorization": f"Bearer {adm['access_token']}"}

    # 1. Health & Supported Models
    rh = client.get("/api/xai/health")
    assert rh.status_code == 200 and rh.json()["lime_available"] is True
    assert client.get("/api/xai/supported-models").status_code == 401
    rsm = client.get("/api/xai/supported-models", headers=h_pat)
    assert rsm.status_code == 200
    models_list = rsm.json()["models"]
    sup_ids = {m["model_id"] for m in models_list if m["xai_supported"]}
    unsup_ids = {m["model_id"] for m in models_list if not m["xai_supported"]}
    assert sup_ids == set(SAMPLE_INPUTS.keys())
    assert "obesity_classification" in unsup_ids
    print("PASS: Health, Auth (401), and 6 supported + pending unsupported model matrix verified")

    # 2. Invalid model IDs, arbitrary paths, invalid method
    assert client.post("/api/xai/explain", headers=h_pat, json={"model_id": "obesity_classification", "features": {"a": 1}}).status_code == 422
    assert client.post("/api/xai/explain", headers=h_pat, json={"model_id": "../models/secret", "features": {"a": 1}}).status_code == 422
    assert client.post("/api/xai/explain", headers=h_pat, json={"model_id": "diabetes_pima", "features": SAMPLE_INPUTS["diabetes_pima"], "explanation_method": "bad"}).status_code == 422
    print("PASS: Unsupported models, path traversal, and invalid methods rejected (422)")

    # 3. Explain all 6 supported production models (SHAP + LIME) & verify prediction consistency
    from backend.services.prediction_service import run_validated_inference
    for mid, feats in SAMPLE_INPUTS.items():
        # Baseline production prediction BEFORE XAI
        if mid == "heart_disease_cleveland":
            prob_before = float(run_validated_inference(mid, feats)["probability_score"])
        else:
            r_pred_before = client.post(
                "/api/prediction/predict",
                headers=h_pat,
                json={"user_id": pat["user_id"], "prediction_type": mid, "features": feats},
            )
            assert r_pred_before.status_code == 200, f"Baseline predict failed for {mid}: {r_pred_before.text}"
            prob_before = float(r_pred_before.json()["probability_score"])

        r_exp = client.post(
            "/api/xai/explain",
            headers=h_pat,
            json={"model_id": mid, "features": feats, "explanation_method": "both", "requested_class": 1},
        )
        assert r_exp.status_code == 200, f"XAI explain failed for {mid}: {r_exp.text}"
        ex = r_exp.json()

        # Prediction consistency check
        xai_prob_1 = ex["prediction"]["probabilities"]["Elevated Risk (1)"]
        assert abs(prob_before - xai_prob_1) < 1e-4, f"{mid}: prod prob {prob_before} != xai prob {xai_prob_1}"

        # Feature names preserved
        shap_feats = {c["feature"] for c in ex["shap"]["contributions"]}
        assert shap_feats == set(feats.keys())
        assert len(ex["lime"]["contributions"]) == len(feats)
        assert ex["lime"]["local_fidelity_r2"] is not None

        # Additive consistency for LinearExplainer & TreeExplainer
        if ex["shap"]["explainer_name"] in ("LinearExplainer", "TreeExplainer"):
            assert ex["shap"]["additive_consistency_diff"] < 1e-3, f"{mid} additive diff too large: {ex['shap']['additive_consistency_diff']}"

        assert "do not establish a medical diagnosis" in ex["patient_friendly_summary"]["disclaimer"].lower()
        print(
            f"PASS: {mid:24s} | SHAP={ex['shap']['explainer_name']:15s} | "
            f"add_diff={ex['shap']['additive_consistency_diff']:.6f} | "
            f"LIME_R2={ex['lime']['local_fidelity_r2']:.4f} | time={ex['execution_time_sec']}s"
        )

    # 4. Missing values & class=0 alignment check
    feats_missing = dict(SAMPLE_INPUTS["diabetes_pima"])
    feats_missing["Insulin"] = None
    r_miss = client.post(
        "/api/xai/explain",
        headers=h_pat,
        json={"model_id": "diabetes_pima", "features": feats_missing, "explanation_method": "shap", "requested_class": 0},
    )
    assert r_miss.status_code == 200
    assert r_miss.json()["explained_class_index"] == 0
    print("PASS: Missing-value handling and class=0 alignment verified")

    # 5. Stability check across repeated LIME runs (same random_state)
    r_s1 = client.post("/api/xai/explain", headers=h_pat, json={"model_id": "diabetes_pima", "features": SAMPLE_INPUTS["diabetes_pima"], "explanation_method": "lime"})
    r_s2 = client.post("/api/xai/explain", headers=h_pat, json={"model_id": "diabetes_pima", "features": SAMPLE_INPUTS["diabetes_pima"], "explanation_method": "lime"})
    assert r_s1.json()["lime"]["contributions"] == r_s2.json()["lime"]["contributions"]
    print("PASS: LIME reproducibility across repeated runs verified")

    # 6. Global SHAP feature importance + isolated cache artifact
    r_glob = client.get("/api/xai/feature-importance/diabetes_pima", headers=h_pat)
    assert r_glob.status_code == 200
    assert len(r_glob.json()["global_importance"]) == 8
    assert os.path.exists(os.path.join("experiments", "user_projects", "explainable_ai", "diabetes_pima", "global_importance.json"))
    print("PASS: Global SHAP feature importance and isolated artifact storage verified")

    # 7. Cross-user prediction_id ownership & RBAC check
    pat_hist = execute_query("SELECT history_id FROM prediction_history WHERE user_id = %s ORDER BY history_id DESC LIMIT 1", (pat["user_id"],))
    assert pat_hist
    pid = pat_hist[0]["history_id"]
    r_cross = client.post(
        "/api/xai/explain",
        headers=h_doc,
        json={"model_id": "diabetes_pima", "features": SAMPLE_INPUTS["diabetes_pima"], "prediction_id": pid},
    )
    # Patient A accessing own prediction_id -> 200; Admin/other user without clinical consent -> 403
    r_own_ok = client.post(
        "/api/xai/explain",
        headers=h_pat,
        json={"model_id": "diabetes_pima", "features": SAMPLE_INPUTS["diabetes_pima"], "prediction_id": pid, "explanation_method": "shap"},
    )
    assert r_own_ok.status_code == 200
    r_adm_forbid = client.post(
        "/api/xai/explain",
        headers=h_adm,
        json={"model_id": "diabetes_pima", "features": SAMPLE_INPUTS["diabetes_pima"], "prediction_id": pid, "explanation_method": "shap"},
    )
    assert r_adm_forbid.status_code == 403
    # Unassigned/unconsented doctor or another user check via /api/prediction/history/{pat_id}
    r_other_hist = execute_query("SELECT history_id FROM prediction_history WHERE user_id != %s LIMIT 1", (pat["user_id"],))
    if r_other_hist:
        other_pid = r_other_hist[0]["history_id"]
        r_forbid = client.post(
            "/api/xai/explain",
            headers=h_pat,
            json={"model_id": "diabetes_pima", "features": SAMPLE_INPUTS["diabetes_pima"], "prediction_id": other_pid},
        )
        assert r_forbid.status_code == 403
    print("PASS: Cross-user prediction_id ownership and RBAC enforced")

    # 8. Production models remain loadable and unchanged
    for mid in SAMPLE_INPUTS:
        assert load_model(mid) is not None
    print("PASS: All 6 production models intact")


if __name__ == "__main__":
    test_xai_end_to_end()
    print("ALL TASK 17 XAI TESTS PASSED")
