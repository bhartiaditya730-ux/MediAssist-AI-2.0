"""
Comprehensive Phase 4 Stage 3 End-to-End Test Suite

Verifies:
1. Streamlit server responsiveness
2. FastAPI backend and swagger docs
3. User authentication & session simulation
4. ML Models status endpoint
5. Clinical Diabetes Screening (High Risk - HistGradientBoosting 100k)
6. Clinical Diabetes Screening (Low Risk)
7. Diabetes Screening (PIMA Benchmark model)
8. Respiratory & Lung Cancer Symptom Screening
9. Actuarial Healthcare Cost Estimation (Random Forest Regressor)
10. MySQL Database persistence in prediction_history
11. Prediction history retrieval endpoint
"""

import os
import requests
import json
import mysql.connector
from dotenv import load_dotenv

load_dotenv(r"D:\python_ml_project\.env")

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
STREAMLIT_URL = "http://127.0.0.1:8501"

TEST_USER_EMAIL = "phase4_ml_qa@example.com"
TEST_USER_PASS = "ValidPassword123!"
TEST_USER_NAME = "Dr. QA Evaluator"

test_results = []

def log_test(step_num, title, success, details=""):
    test_results.append({"step": step_num, "title": title, "passed": success, "details": details})
    symbol = "✅ [PASS]" if success else "❌ [FAIL]"
    print(f"{symbol} Step {step_num:02d}: {title} | {details}")

def main():
    print("=" * 70)
    print("PHASE 4 STAGE 3: FULL STACK E2E INTEGRATION & ML INFERENCE TESTS")
    print("=" * 70 + "\n")

    user_id = None

    try:
        # Step 1: Streamlit health check
        r_st = requests.get(STREAMLIT_URL, timeout=5)
        log_test(1, "Streamlit Frontend Health", r_st.status_code == 200, f"HTTP {r_st.status_code}")

        # Step 2: FastAPI health / docs check
        r_api = requests.get(f"{BACKEND_URL}/api/docs", timeout=5)
        log_test(2, "FastAPI Backend & OpenAPI Docs", r_api.status_code == 200, f"HTTP {r_api.status_code}")

        # Step 3: Register / Login QA test patient
        reg_payload = {"name": TEST_USER_NAME, "email": TEST_USER_EMAIL, "password": TEST_USER_PASS}
        r_reg = requests.post(f"{BACKEND_URL}/api/users/register", json=reg_payload, timeout=5)
        # 201 if created, 400 if already exists
        login_payload = {"email": TEST_USER_EMAIL, "password": TEST_USER_PASS}
        r_log = requests.post(f"{BACKEND_URL}/api/users/login", json=login_payload, timeout=5)
        login_ok = r_log.status_code == 200 and "user_id" in r_log.json()
        if login_ok:
            user_id = r_log.json()["user_id"]
        log_test(3, "Patient Authentication & Session", login_ok, f"Authenticated user_id={user_id}")

        # Step 4: ML Models status endpoint
        r_models = requests.get(f"{BACKEND_URL}/api/prediction/models", timeout=5)
        m_data = r_models.json()
        all_models_loaded = (
            r_models.status_code == 200 and
            m_data.get("diabetes_large", {}).get("loaded") is True and
            m_data.get("diabetes_pima", {}).get("loaded") is True and
            m_data.get("lung_cancer", {}).get("loaded") is True and
            m_data.get("insurance", {}).get("loaded") is True
        )
        log_test(4, "ML Model Registry Check", all_models_loaded, f"Models active: {list(m_data.keys())}")

        # Step 5: Clinical Diabetes Screening (High Risk - HistGradientBoosting 100k)
        payload_diab_high = {
            "user_id": user_id,
            "prediction_type": "diabetes",
            "model_choice": "large",
            "age": 62,
            "gender": "Male",
            "bmi": 34.2,
            "hypertension": 1,
            "heart_disease": 1,
            "smoking_history": "former",
            "HbA1c_level": 8.1,
            "blood_glucose_level": 210.0,
            "symptoms": ["Fatigue", "Frequent urination", "Excessive thirst"]
        }
        r_dh = requests.post(f"{BACKEND_URL}/api/prediction/predict", json=payload_diab_high, timeout=10)
        dh_data = r_dh.json()
        dh_ok = (
            r_dh.status_code == 200 and
            "Diabetes" in dh_data.get("predicted_disease", "") and
            dh_data.get("risk_level") == "High" and
            dh_data.get("confidence", 0) > 80.0
        )
        log_test(
            5, "Clinical Diabetes Screening (High Risk)", dh_ok,
            f"Result: {dh_data.get('predicted_disease')}, Confidence: {dh_data.get('confidence')}%, Risk: {dh_data.get('risk_level')}"
        )

        # Step 6: Clinical Diabetes Screening (Low Risk)
        payload_diab_low = {
            "user_id": user_id,
            "prediction_type": "diabetes",
            "model_choice": "large",
            "age": 24,
            "gender": "Female",
            "bmi": 21.5,
            "hypertension": 0,
            "heart_disease": 0,
            "smoking_history": "never",
            "HbA1c_level": 4.9,
            "blood_glucose_level": 88.0,
            "symptoms": []
        }
        r_dl = requests.post(f"{BACKEND_URL}/api/prediction/predict", json=payload_diab_low, timeout=10)
        dl_data = r_dl.json()
        dl_ok = (
            r_dl.status_code == 200 and
            "Low Risk" in dl_data.get("predicted_disease", "") and
            dl_data.get("risk_level") == "Low"
        )
        log_test(
            6, "Clinical Diabetes Screening (Low Risk)", dl_ok,
            f"Result: {dl_data.get('predicted_disease')}, Confidence: {dl_data.get('confidence')}%, Risk: {dl_data.get('risk_level')}"
        )

        # Step 7: Diabetes Screening (PIMA Benchmark model)
        payload_diab_pima = {
            "user_id": user_id,
            "prediction_type": "diabetes",
            "model_choice": "pima",
            "age": 45,
            "gender": "Female",
            "bmi": 31.0,
            "pregnancies": 2,
            "blood_glucose_level": 150.0,
            "blood_pressure": 78.0,
            "skin_thickness": 25.0,
            "insulin": 120.0,
            "diabetes_pedigree": 0.55
        }
        r_dp = requests.post(f"{BACKEND_URL}/api/prediction/predict", json=payload_diab_pima, timeout=10)
        dp_data = r_dp.json()
        dp_ok = (
            r_dp.status_code == 200 and
            "PIMA" in dp_data.get("model_version", "") and
            dp_data.get("confidence", 0) > 0
        )
        log_test(
            7, "Diabetes Screening (PIMA Benchmark)", dp_ok,
            f"Result: {dp_data.get('predicted_disease')}, Confidence: {dp_data.get('confidence')}%, Engine: {dp_data.get('model_version')}"
        )

        # Step 8: Respiratory & Lung Cancer Symptom Screening
        payload_lung = {
            "user_id": user_id,
            "prediction_type": "lung_cancer",
            "age": 58,
            "gender": "Male",
            "symptoms": ["Cough", "Shortness of breath", "Chest pain", "Wheezing", "Smoking"]
        }
        r_lung = requests.post(f"{BACKEND_URL}/api/prediction/predict", json=payload_lung, timeout=10)
        lung_data = r_lung.json()
        lung_ok = (
            r_lung.status_code == 200 and
            "Respiratory" in lung_data.get("predicted_disease", "") and
            "DISCLAIMER" in lung_data.get("information", "")
        )
        log_test(
            8, "Respiratory Symptom Screening with Clinical Disclaimer", lung_ok,
            f"Result: {lung_data.get('predicted_disease')}, Risk: {lung_data.get('risk_level')}"
        )

        # Step 9: Actuarial Healthcare Cost Estimation (Random Forest Regressor)
        payload_ins = {
            "user_id": user_id,
            "prediction_type": "insurance",
            "age": 42,
            "gender": "Male",
            "bmi": 28.4,
            "children": 2,
            "smoker": "yes",
            "region": "southeast"
        }
        r_ins = requests.post(f"{BACKEND_URL}/api/prediction/predict", json=payload_ins, timeout=10)
        ins_data = r_ins.json()
        cost = ins_data.get("estimated_cost", 0.0)
        ins_ok = (
            r_ins.status_code == 200 and
            cost > 5000.0 and
            "RandomForest" in ins_data.get("model_version", "")
        )
        log_test(
            9, "Healthcare Expense Regressor (Random Forest)", ins_ok,
            f"Estimated Cost: ${cost:,.2f}, Tier: {ins_data.get('risk_level')}, Engine: {ins_data.get('model_version')}"
        )

        # Step 10: Verify MySQL persistence in prediction_history via backend.database
        from backend.database import execute_query
        count_rows = execute_query(
            "SELECT COUNT(*) AS cnt FROM prediction_history WHERE user_id = %s",
            (user_id,)
        )
        db_cnt = count_rows[0]["cnt"] if count_rows else 0
        db_ok = db_cnt >= 5  # We ran 5 predictions for this user
        log_test(
            10, "MySQL prediction_history Persistence Check", db_ok,
            f"Total persisted predictions in MySQL for user #{user_id}: {db_cnt}"
        )

        # Step 11: Prediction History API Retrieval
        r_hist = requests.get(f"{BACKEND_URL}/api/prediction/history/{user_id}", timeout=10)
        hist_data = r_hist.json()
        hist_ok = (
            r_hist.status_code == 200 and
            len(hist_data) >= 5 and
            "created_at" in hist_data[0]
        )
        log_test(
            11, "Prediction History API Retrieval", hist_ok,
            f"Successfully returned {len(hist_data)} history records with formatted timestamps"
        )

    except Exception as e:
        log_test(99, "Exception in Test Suite Execution", False, str(e))

    # Summary
    passed_count = sum(1 for t in test_results if t["passed"])
    total_count = len(test_results)
    print("\n" + "=" * 70)
    print(f"TEST EXECUTION SUMMARY: {passed_count}/{total_count} PASSED")
    print("=" * 70)

    if passed_count == total_count:
        print("\n🎉 ALL PHASE 4 STAGE 3 INTEGRATION TESTS COMPLETED SUCCESSFULLY!")
    else:
        print("\n⚠️ SOME INTEGRATION TESTS FAILED. PLEASE INSPECT LOGS ABOVE.")

if __name__ == "__main__":
    main()
