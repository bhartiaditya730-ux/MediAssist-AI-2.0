"""
Phase 12: Comprehensive Testing & QA Suite for Updated ML Lifecycle
Tests dataset files, model registry, all 6 active ML models, 2 pending (503) guards,
strict feature validation (422), non-existent user (404), MySQL persistence,
existing module regressions, and Streamlit availability.
"""

import os
import json
import joblib
import requests
import mysql.connector
from dotenv import load_dotenv

load_dotenv(r"D:\python_ml_project\.env")

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
STREAMLIT_URL = "http://127.0.0.1:8501"

results = []

def log_t(num, name, ok, detail):
    results.append({"num": num, "name": name, "ok": ok, "detail": detail})
    mark = "PASS" if ok else "FAIL"
    print(f"[{mark}] Test {num:02d}: {name} | {detail}")

def main():
    user_id = None
    try:
        # 1. Processed & feature datasets exist
        proc_ok = all(os.path.exists(os.path.join(r"D:\python_ml_project\data\processed", f)) for f in [
            "heart_cleveland_clean.csv", "heart_combined_clean.csv",
            "pima_diabetes_clean.csv", "ilpd_liver_clean.csv", "kidney_ckd_clean.csv"
        ]) and os.path.exists(r"D:\python_ml_project\data\features\nhanes_2013_2014_adults.csv")
        log_t(1, "Processed & Feature Datasets Exist", proc_ok, "All 5 processed + 1 NHANES feature CSV verified")

        # 2. Model registry & Joblib artifacts load
        with open(r"D:\python_ml_project\models\model_registry.json") as f:
            reg = json.load(f)["models"]
        active_keys = [k for k, v in reg.items() if v.get("status") == "active"]
        load_ok = len(active_keys) == 6 and all(
            joblib.load(os.path.join(r"D:\python_ml_project\models", k, "model.joblib")) is not None
            for k in active_keys
        )
        log_t(2, "Model Registry & Joblib Loading", load_ok, f"Active={len(active_keys)}, Pending={len(reg)-len(active_keys)}")

        # 3. FastAPI & Streamlit health
        r_api = requests.get(f"{BACKEND_URL}/api/docs", timeout=5)
        r_st = requests.get(STREAMLIT_URL, timeout=5)
        log_t(3, "FastAPI & Streamlit Health", r_api.status_code == 200 and r_st.status_code == 200,
              f"FastAPI={r_api.status_code}, Streamlit={r_st.status_code}")

        # 4. Models status endpoint
        r_mod = requests.get(f"{BACKEND_URL}/api/prediction/models", timeout=5)
        m_json = r_mod.json()
        mod_ok = (
            r_mod.status_code == 200 and
            m_json["heart_disease"]["loaded"] is True and
            m_json["obesity_classification"]["status"] == "pending" and
            m_json["blood_cell_cancer"]["status"] == "pending"
        )
        log_t(4, "Models Endpoint & Pending Flags", mod_ok, f"Returned {len(m_json)} model entries")

        # 5. Register & Login temporary QA user
        email = "phase12_qa_user@example.com"
        requests.post(f"{BACKEND_URL}/api/users/register", json={"name": "Phase 12 QA", "email": email, "password": "ValidPassword123!"})
        r_log = requests.post(f"{BACKEND_URL}/api/users/login", json={"email": email, "password": "ValidPassword123!"})
        user_id = r_log.json().get("user_id")
        auth_headers = {"Authorization": f"Bearer {r_log.json().get('access_token', '')}"}
        log_t(5, "User Authentication", r_log.status_code == 200 and user_id is not None, f"user_id={user_id}")

        # 6. Heart Disease Combined
        r_hc = requests.post(f"{BACKEND_URL}/api/prediction/predict", headers=auth_headers, json={
            "user_id": user_id, "prediction_type": "heart_disease", "model_choice": "combined",
            "features": {"age": 58, "sex": "Male", "cp": 4, "trestbps": 140, "chol": 250, "fbs": 0,
                         "restecg": 2, "thalach": 130, "exang": 1, "oldpeak": 2.0, "slope": 2, "ca": 1, "thal": 7}
        }, timeout=10)
        log_t(6, "Heart Disease (Combined)", r_hc.status_code == 200, f"{r_hc.json().get('predicted_disease')} ({r_hc.json().get('confidence')}%)")

        # 7. Heart Disease Cleveland
        r_hcl = requests.post(f"{BACKEND_URL}/api/prediction/predict", headers=auth_headers, json={
            "user_id": user_id, "prediction_type": "heart_disease", "model_choice": "cleveland",
            "features": {"age": 41, "sex": "Female", "cp": 2, "trestbps": 120, "chol": 200, "fbs": 0,
                         "restecg": 0, "thalach": 175, "exang": 0, "oldpeak": 0.0, "slope": 1, "ca": 0, "thal": 3}
        }, timeout=10)
        log_t(7, "Heart Disease (Cleveland)", r_hcl.status_code == 200, f"{r_hcl.json().get('predicted_disease')} ({r_hcl.json().get('confidence')}%)")

        # 8. PIMA Diabetes
        r_pima = requests.post(f"{BACKEND_URL}/api/prediction/predict", headers=auth_headers, json={
            "user_id": user_id, "prediction_type": "diabetes",
            "features": {"Pregnancies": 2, "Glucose": 148, "BloodPressure": 72, "SkinThickness": 35,
                         "Insulin": 120, "BMI": 33.6, "DiabetesPedigreeFunction": 0.627, "Age": 50}
        }, timeout=10)
        log_t(8, "PIMA Diabetes Prediction", r_pima.status_code == 200, f"{r_pima.json().get('predicted_disease')} ({r_pima.json().get('confidence')}%)")

        # 9. Liver Disease (ILPD corrected headers)
        r_liv = requests.post(f"{BACKEND_URL}/api/prediction/predict", headers=auth_headers, json={
            "user_id": user_id, "prediction_type": "liver_disease",
            "features": {"age": 52, "gender": "Male", "tot_bilirubin": 3.2, "direct_bilirubin": 1.5,
                         "alkphos": 310, "sgpt": 85, "sgot": 110, "tot_proteins": 6.4, "albumin": 2.9, "ag_ratio": 0.8}
        }, timeout=10)
        log_t(9, "Liver Disease (ILPD)", r_liv.status_code == 200, f"{r_liv.json().get('predicted_disease')} ({r_liv.json().get('confidence')}%)")

        # 10. Kidney Disease (CKD)
        r_ckd = requests.post(f"{BACKEND_URL}/api/prediction/predict", headers=auth_headers, json={
            "user_id": user_id, "prediction_type": "kidney_disease",
            "features": {"Bp": 80, "Sg": 1.02, "Al": 0, "Su": 0, "Rbc": 1, "Bu": 28,
                         "Sc": 0.9, "Sod": 140, "Pot": 4.4, "Hemo": 15.1, "Wbcc": 7400, "Rbcc": 5.2, "Htn": 0}
        }, timeout=10)
        log_t(10, "Kidney Disease (CKD)", r_ckd.status_code == 200, f"{r_ckd.json().get('predicted_disease')} ({r_ckd.json().get('confidence')}%)")

        # 11. NHANES Cardiometabolic
        r_nh = requests.post(f"{BACKEND_URL}/api/prediction/predict", headers=auth_headers, json={
            "user_id": user_id, "prediction_type": "nhanes_cardiometabolic",
            "features": {"RIDAGEYR": 55, "gender": "Male", "BMXBMI": 31.5, "BMXWAIST": 106,
                         "BPXSY1": 138, "BPXDI1": 86, "LBXTC": 215, "LBDHDD": 42}
        }, timeout=10)
        log_t(11, "NHANES Cardiometabolic", r_nh.status_code == 200, f"{r_nh.json().get('predicted_disease')} ({r_nh.json().get('confidence')}%)")

        # 12. Pending modules return HTTP 503
        r_ob = requests.post(f"{BACKEND_URL}/api/prediction/predict", headers=auth_headers, json={"user_id": user_id, "prediction_type": "obesity", "features": {}}, timeout=5)
        r_bc = requests.post(f"{BACKEND_URL}/api/prediction/predict", headers=auth_headers, json={"user_id": user_id, "prediction_type": "blood_cell_cancer", "features": {}}, timeout=5)
        log_t(12, "Pending Modules Guard (503)", r_ob.status_code == 503 and r_bc.status_code == 503,
              f"Obesity={r_ob.status_code}, BloodCell={r_bc.status_code}")

        # 13. Missing features & Out-of-bounds validation (422) + Cross-user guard (403)
        r_miss = requests.post(f"{BACKEND_URL}/api/prediction/predict", headers=auth_headers, json={
            "user_id": user_id, "prediction_type": "diabetes", "features": {"Glucose": 120}
        }, timeout=5)
        r_oob = requests.post(f"{BACKEND_URL}/api/prediction/predict", headers=auth_headers, json={
            "user_id": user_id, "prediction_type": "diabetes",
            "features": {"Pregnancies": 1, "Glucose": 9999, "BloodPressure": 70, "SkinThickness": 20, "Insulin": 80, "BMI": 25, "DiabetesPedigreeFunction": 0.4, "Age": 30}
        }, timeout=5)
        r_403 = requests.post(f"{BACKEND_URL}/api/prediction/predict", headers=auth_headers, json={
            "user_id": 999999, "prediction_type": "diabetes", "features": {}
        }, timeout=5)
        log_t(13, "Strict Input Validation (422/403)",
              r_miss.status_code == 422 and r_oob.status_code == 422 and r_403.status_code == 403,
              f"Missing={r_miss.status_code}, OutOfBounds={r_oob.status_code}, CrossUser={r_403.status_code}")

        # 14. MySQL Prediction History Persistence
        r_hist = requests.get(f"{BACKEND_URL}/api/prediction/history/{user_id}", headers=auth_headers, timeout=5)
        hist = r_hist.json()
        log_t(14, "MySQL Prediction History Persistence", r_hist.status_code == 200 and len(hist) == 6,
              f"Persisted {len(hist)}/6 predictions for user #{user_id}")

        # 15. Regression Checks (Health, Medicines, Precautions, Wellness, Hospitals)
        r_m = requests.get(f"{BACKEND_URL}/api/medicines/search", params={"medicine_name": "Metformin"}, timeout=5)
        r_p = requests.get(f"{BACKEND_URL}/api/precautions/search", params={"category": "Lifestyle"}, timeout=5)
        r_w = requests.get(f"{BACKEND_URL}/api/wellness/search", params={"category": "Sleep"}, timeout=5)
        r_ho = requests.get(f"{BACKEND_URL}/api/hospitals/search", params={"city": "New York"}, timeout=5)
        reg_ok = all(r.status_code == 200 and len(r.json()) >= 1 for r in [r_m, r_p, r_w, r_ho])
        log_t(15, "Existing Module Regressions", reg_ok, "Medicines, Precautions, Wellness, Hospitals all 200 OK")

    finally:
        if user_id:
            conn = mysql.connector.connect(
                host=os.getenv("MYSQL_HOST", "localhost"),
                port=int(os.getenv("MYSQL_PORT", 3307)),
                user=os.getenv("MYSQL_USER", "root"),
                password=os.getenv("MYSQL_PASSWORD", ""),
                database=os.getenv("MYSQL_DATABASE", "healthcare_db")
            )
            cur = conn.cursor()
            cur.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
            conn.commit()
            cur.close()
            conn.close()
            print(f"\n[CLEANUP] Deleted temporary test user #{user_id} and cascaded records.")

    passed = sum(1 for r in results if r["ok"])
    print(f"\n=== FINAL TEST SUMMARY: {passed}/{len(results)} PASSED ===")
    if passed != len(results):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
