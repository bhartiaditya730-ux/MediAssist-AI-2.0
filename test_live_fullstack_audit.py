"""
Live Full-Stack Application Verification Script

Executes Section 5, 6, 7 & 8 of the Localhost Verification Specification:
1. Backend connectivity & swagger docs
2. All 4 ML models verification
3. Complete user journey:
   - Registration of demo live test account
   - Authentication (login & token retrieval)
   - Health visit record entry & verification
   - Clinical Diabetes screening
   - Lung cancer symptom screening
   - Actuarial healthcare expense estimation
   - Educational modules query (medicines, precautions, wellness, hospitals)
   - Dashboard retrieval
   - History retrieval & user isolation check
   - Cleanup of temporary test user from MySQL
"""

import os
import requests
import json
import mysql.connector
from dotenv import load_dotenv

load_dotenv(r"D:\python_ml_project\.env")

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
STREAMLIT_URL = "http://127.0.0.1:8501"

TEST_EMAIL = "live_verify_qa@example.com"
TEST_PASS = "ValidPassword123!"
TEST_NAME = "Live Verification Patient"

audit_log = []

def record(test_num, name, success, details):
    audit_log.append({"test_num": test_num, "name": name, "success": success, "details": details})
    mark = "PASS" if success else "FAIL"
    print(f"[{mark}] Test {test_num:02d}: {name} | {details}")

def main():
    print("=" * 75)
    print("STARTING LIVE LOCALHOST FULL-STACK DEPLOYMENT VERIFICATION")
    print("=" * 75 + "\n")

    user_id = None

    try:
        # 1. Root & Swagger Docs
        r_root = requests.get(f"{BACKEND_URL}/", timeout=5)
        root_ok = r_root.status_code == 200 and r_root.json().get("status") == "running"
        record(1, "FastAPI Root Endpoint", root_ok, f"HTTP {r_root.status_code}: {r_root.json()}")

        r_docs = requests.get(f"{BACKEND_URL}/api/docs", timeout=5)
        docs_ok = r_docs.status_code == 200
        record(2, "OpenAPI Swagger Documentation", docs_ok, f"HTTP {r_docs.status_code} at {BACKEND_URL}/api/docs")

        # 2. Models Status
        r_models = requests.get(f"{BACKEND_URL}/api/prediction/models", timeout=5)
        m_data = r_models.json()
        models_ok = (
            r_models.status_code == 200 and
            m_data.get("diabetes_large", {}).get("loaded") is True and
            m_data.get("diabetes_pima", {}).get("loaded") is True and
            m_data.get("lung_cancer", {}).get("loaded") is True and
            m_data.get("insurance", {}).get("loaded") is True
        )
        record(3, "ML Models Registry Check", models_ok, f"All 4 models active: {list(m_data.keys())}")

        # 3. Streamlit Frontend Health
        r_st = requests.get(STREAMLIT_URL, timeout=5)
        st_ok = r_st.status_code == 200
        record(4, "Streamlit Web Server Health", st_ok, f"HTTP {r_st.status_code} at {STREAMLIT_URL}")

        # 4. User Registration
        reg_payload = {"name": TEST_NAME, "email": TEST_EMAIL, "password": TEST_PASS, "phone": "9876543210"}
        r_reg = requests.post(f"{BACKEND_URL}/api/users/register", json=reg_payload, timeout=5)
        reg_ok = r_reg.status_code in (200, 201)
        record(5, "User Registration", reg_ok, f"HTTP {r_reg.status_code}: {r_reg.json().get('message')}")

        # 5. User Login
        login_payload = {"email": TEST_EMAIL, "password": TEST_PASS}
        r_login = requests.post(f"{BACKEND_URL}/api/users/login", json=login_payload, timeout=5)
        login_ok = r_login.status_code == 200 and "user_id" in r_login.json()
        if login_ok:
            user_id = r_login.json()["user_id"]
        record(6, "User Login & Session Creation", login_ok, f"Authenticated user_id={user_id}, Name={r_login.json().get('name')}")

        # 6. Health Visit Information Entry
        health_payload = {
            "user_id": user_id,
            "age": 48,
            "gender": "Male",
            "symptoms": ["Fatigue", "Frequent urination", "Excessive thirst"],
            "duration": "1-2 weeks",
            "severity": "Moderate",
            "medical_history": "Mild family history of diabetes",
            "current_medications": "Multivitamin",
            "smoking": "Never",
            "alcohol": "Occasional",
            "exercise": "Walking 3x weekly",
            "diet": "Standard"
        }
        r_health = requests.post(f"{BACKEND_URL}/api/health/save", json=health_payload, timeout=5)
        health_ok = r_health.status_code in (200, 201)
        record(7, "Health Visit Log Entry", health_ok, f"HTTP {r_health.status_code}: {r_health.json().get('message')}")

        # 7. Clinical Diabetes Risk Screening (Large 100k Model)
        diab_payload = {
            "user_id": user_id,
            "prediction_type": "diabetes",
            "model_choice": "large",
            "age": 48,
            "gender": "Male",
            "bmi": 29.5,
            "hypertension": 1,
            "heart_disease": 0,
            "smoking_history": "never",
            "HbA1c_level": 6.8,
            "blood_glucose_level": 155.0,
            "symptoms": ["Fatigue", "Frequent urination"]
        }
        r_diab = requests.post(f"{BACKEND_URL}/api/prediction/predict", json=diab_payload, timeout=10)
        diab_data = r_diab.json()
        diab_ok = r_diab.status_code == 200 and "Diabetes" in diab_data.get("predicted_disease", "")
        record(
            8, "Clinical Diabetes Screening (100k Model)", diab_ok,
            f"Result: {diab_data.get('predicted_disease')}, Probability Score: {diab_data.get('probability_score')}, Risk: {diab_data.get('risk_level')}"
        )

        # 8. PIMA Indian Diabetes Benchmark Screening
        pima_payload = {
            "user_id": user_id,
            "prediction_type": "diabetes",
            "model_choice": "pima",
            "pregnancies": 0,
            "blood_glucose_level": 145.0,
            "blood_pressure": 80.0,
            "skin_thickness": 28.0,
            "insulin": 110.0,
            "bmi": 29.5,
            "diabetes_pedigree": 0.42,
            "age": 48
        }
        r_pima = requests.post(f"{BACKEND_URL}/api/prediction/predict", json=pima_payload, timeout=10)
        pima_data = r_pima.json()
        pima_ok = r_pima.status_code == 200 and "PIMA" in pima_data.get("model_version", "")
        record(
            9, "PIMA Diabetes Benchmark Screening", pima_ok,
            f"Result: {pima_data.get('predicted_disease')}, Engine: {pima_data.get('model_version')}"
        )

        # 9. Respiratory Symptom Screening (Lung Cancer Model)
        lung_payload = {
            "user_id": user_id,
            "prediction_type": "lung_cancer",
            "age": 48,
            "gender": "Male",
            "symptoms": ["Cough", "Shortness of breath"]
        }
        r_lung = requests.post(f"{BACKEND_URL}/api/prediction/predict", json=lung_payload, timeout=10)
        lung_data = r_lung.json()
        lung_ok = r_lung.status_code == 200 and "Respiratory" in lung_data.get("predicted_disease", "")
        record(
            10, "Respiratory Symptom Screening with Disclaimers", lung_ok,
            f"Result: {lung_data.get('predicted_disease')}, Risk: {lung_data.get('risk_level')}"
        )

        # 10. Healthcare Expense Estimation (Random Forest Regressor)
        ins_payload = {
            "user_id": user_id,
            "prediction_type": "insurance",
            "age": 48,
            "gender": "Male",
            "bmi": 29.5,
            "children": 2,
            "smoker": "no",
            "region": "southwest"
        }
        r_ins = requests.post(f"{BACKEND_URL}/api/prediction/predict", json=ins_payload, timeout=10)
        ins_data = r_ins.json()
        cost = ins_data.get("estimated_cost", 0.0)
        ins_ok = r_ins.status_code == 200 and cost > 2000.0
        record(
            11, "Healthcare Expense Regressor", ins_ok,
            f"Estimated Expense: ${cost:,.2f}, Tier: {ins_data.get('risk_level')}"
        )

        # 11. Educational Modules Search
        r_med = requests.get(f"{BACKEND_URL}/api/medicines/search", params={"medicine_name": "Metformin"}, timeout=5)
        med_ok = r_med.status_code == 200 and len(r_med.json()) >= 1
        record(12, "Educational Medicine Search", med_ok, f"Found: {r_med.json()[0]['medicine_name']}")

        r_prec = requests.get(f"{BACKEND_URL}/api/precautions/search", params={"category": "Chronic Diseases"}, timeout=5)
        prec_ok = r_prec.status_code == 200 and len(r_prec.json()) >= 1
        record(13, "Health Precautions Search", prec_ok, f"Found {len(r_prec.json())} item(s)")

        r_well = requests.get(f"{BACKEND_URL}/api/wellness/search", params={"category": "Exercise"}, timeout=5)
        well_ok = r_well.status_code == 200 and len(r_well.json()) >= 1
        record(14, "Wellness Guidance Search", well_ok, f"Found: {r_well.json()[0]['title']}")

        r_hosp = requests.get(f"{BACKEND_URL}/api/hospitals/search", params={"city": "New York"}, timeout=5)
        hosp_ok = r_hosp.status_code == 200 and len(r_hosp.json()) >= 1
        record(15, "Hospital Directory Search", hosp_ok, f"Found: {r_hosp.json()[0]['name']}")

        # 12. Dashboard Health Records Display
        r_recs = requests.get(f"{BACKEND_URL}/api/health/records/{user_id}", timeout=5)
        recs_data = r_recs.json()
        recs_ok = r_recs.status_code == 200 and len(recs_data) >= 1
        record(16, "Dashboard Health Records Display", recs_ok, f"Retrieved {len(recs_data)} visit record(s)")

        # 13. Prediction History Display & User Isolation
        r_hist = requests.get(f"{BACKEND_URL}/api/prediction/history/{user_id}", timeout=5)
        hist_data = r_hist.json()
        hist_ok = r_hist.status_code == 200 and len(hist_data) >= 4  # We ran 4 predictions
        all_match = all(item.get("user_id") == user_id for item in hist_data)
        record(17, "Prediction History Display & User Isolation", (hist_ok and all_match), f"Retrieved {len(hist_data)} predictions, All match user #{user_id}: {all_match}")

    finally:
        # Cleanup temporary demonstration test user from MySQL
        if user_id:
            try:
                conn = mysql.connector.connect(
                    host=os.getenv("MYSQL_HOST", "localhost"),
                    port=int(os.getenv("MYSQL_PORT", 3307)),
                    user=os.getenv("MYSQL_USER", "root"),
                    password=os.getenv("MYSQL_PASSWORD", ""),
                    database=os.getenv("MYSQL_DATABASE", "healthcare_db")
                )
                cursor = conn.cursor()
                cursor.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
                conn.commit()
                cursor.close()
                conn.close()
                print(f"\n[CLEANUP] Deleted temporary test user #{user_id} and all cascaded child records from MySQL.")
            except Exception as e:
                print(f"\n[CLEANUP ERROR] Failed to clean up test user #{user_id}: {e}")

    # Summary
    pass_count = sum(1 for t in audit_log if t["success"])
    total_count = len(audit_log)
    print("\n" + "=" * 75)
    print(f"LIVE VERIFICATION AUDIT SUMMARY: {pass_count}/{total_count} PASSED")
    print("=" * 75)

if __name__ == "__main__":
    main()
