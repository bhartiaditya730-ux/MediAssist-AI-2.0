"""
Automated Test Suite for FastAPI Backend Endpoints
Tests all 13 routes against the running backend server and cleans up test data.
"""

import requests
import sys

BASE_URL = "http://127.0.0.1:8000"
TEST_EMAIL = "phase2_qa_test@example.com"
TEST_PASSWORD = "TestSecurePassword123!"
TEST_NAME = "Phase 2 QA Tester"

test_results = []


def record_result(test_num, name, method, endpoint, status_code, expected_status, success, details=""):
    test_results.append({
        "num": test_num,
        "name": name,
        "method": method,
        "endpoint": endpoint,
        "status_code": status_code,
        "expected_status": expected_status,
        "success": success,
        "details": details
    })
    mark = "[PASS]" if success else "[FAIL]"
    print(f"{mark} Test {test_num:02d}: {method} {endpoint} -> HTTP {status_code} (Expected {expected_status}) | {details}")


def run_tests():
    created_user_id = None
    created_record_id = None

    try:
        # 1. GET /
        r = requests.get(f"{BASE_URL}/", timeout=5)
        ok = r.status_code == 200 and r.json().get("status") == "running"
        record_result(1, "Root Endpoint", "GET", "/", r.status_code, 200, ok, f"Version: {r.json().get('version')}")

        # 2. GET /api/health
        r = requests.get(f"{BASE_URL}/api/health", timeout=5)
        ok = r.status_code == 200 and r.json().get("status") == "healthy"
        record_result(2, "Health Check", "GET", "/api/health", r.status_code, 200, ok, f"Service: {r.json().get('service')}")

        # 3. POST /api/users/register
        reg_payload = {
            "name": TEST_NAME,
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        }
        r = requests.post(f"{BASE_URL}/api/users/register", json=reg_payload, timeout=5)
        ok = r.status_code == 201
        record_result(3, "User Registration", "POST", "/api/users/register", r.status_code, 201, ok, r.json().get("message", ""))

        # 4. POST /api/users/login
        login_payload = {
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        }
        r = requests.post(f"{BASE_URL}/api/users/login", json=login_payload, timeout=5)
        ok = r.status_code == 200 and "user_id" in r.json()
        if ok:
            created_user_id = r.json()["user_id"]
        record_result(4, "User Login", "POST", "/api/users/login", r.status_code, 200, ok, f"User ID: {created_user_id}")

        # 5. GET /api/users/{user_id}
        if created_user_id:
            r = requests.get(f"{BASE_URL}/api/users/{created_user_id}", timeout=5)
            ok = r.status_code == 200 and r.json().get("email") == TEST_EMAIL
            record_result(5, "Get User Profile", "GET", f"/api/users/{created_user_id}", r.status_code, 200, ok, f"Name: {r.json().get('name')}")
        else:
            record_result(5, "Get User Profile", "GET", "/api/users/{id}", 0, 200, False, "Skipped: login failed")

        # 6. POST /api/health/save
        if created_user_id:
            health_payload = {
                "user_id": created_user_id,
                "age": 28,
                "gender": "Female",
                "symptoms": ["Headache", "Fatigue", "Mild Fever"],
                "duration": "1-3 days",
                "severity": "Moderate",
                "medical_history": "No major conditions",
                "current_medications": "None",
                "smoking": "Never",
                "alcohol": "None",
                "exercise": "Weekly",
                "diet": "Regular"
            }
            r = requests.post(f"{BASE_URL}/api/health/save", json=health_payload, timeout=5)
            ok = r.status_code == 201
            record_result(6, "Save Health Record", "POST", "/api/health/save", r.status_code, 201, ok, r.json().get("message", ""))
        else:
            record_result(6, "Save Health Record", "POST", "/api/health/save", 0, 201, False, "Skipped: no user")

        # 7. GET /api/health/records/{user_id}
        if created_user_id:
            r = requests.get(f"{BASE_URL}/api/health/records/{created_user_id}", timeout=5)
            data = r.json()
            ok = r.status_code == 200 and isinstance(data, list) and len(data) >= 1 and isinstance(data[0]["symptoms"], list)
            symptom_sample = data[0]["symptoms"] if ok else []
            record_result(7, "Get Health Records", "GET", f"/api/health/records/{created_user_id}", r.status_code, 200, ok, f"Found {len(data)} record(s), symptoms type=list: {symptom_sample}")
        else:
            record_result(7, "Get Health Records", "GET", "/api/health/records/{id}", 0, 200, False, "Skipped: no user")

        # 8. POST /api/prediction/predict (Phase 4: ML models connected, returns 200)
        if created_user_id:
            pred_payload = {
                "user_id": created_user_id,
                "prediction_type": "diabetes",
                "model_choice": "large",
                "age": 45,
                "gender": "Female",
                "bmi": 26.5,
                "hypertension": 0,
                "heart_disease": 0,
                "smoking_history": "never",
                "HbA1c_level": 5.4,
                "blood_glucose_level": 98.0,
                "symptoms": ["Fatigue"]
            }
            r = requests.post(f"{BASE_URL}/api/prediction/predict", json=pred_payload, timeout=5)
            ok = r.status_code == 200 and r.json().get("model_connected") is True
            record_result(8, "Predict Disease", "POST", "/api/prediction/predict", r.status_code, 200, ok, f"{r.json().get('predicted_disease')} (model_connected={r.json().get('model_connected')})")
        else:
            record_result(8, "Predict Disease", "POST", "/api/prediction/predict", 0, 200, False, "Skipped: no user")

        # 9. GET /api/prediction/history/{user_id}
        if created_user_id:
            r = requests.get(f"{BASE_URL}/api/prediction/history/{created_user_id}", timeout=5)
            ok = r.status_code == 200 and isinstance(r.json(), list)
            record_result(9, "Prediction History", "GET", f"/api/prediction/history/{created_user_id}", r.status_code, 200, ok, f"Records returned: {len(r.json())}")
        else:
            record_result(9, "Prediction History", "GET", "/api/prediction/history/{id}", 0, 200, False, "Skipped: no user")

        # 10. GET /api/medicines/search
        r = requests.get(f"{BASE_URL}/api/medicines/search", params={"medicine_name": "Paracetamol"}, timeout=5)
        ok = r.status_code == 200 and len(r.json()) >= 1
        med_name = r.json()[0].get("medicine_name") if ok else ""
        record_result(10, "Search Medicines", "GET", "/api/medicines/search", r.status_code, 200, ok, f"Found medicine: {med_name}")

        # 11. GET /api/precautions/search
        r = requests.get(f"{BASE_URL}/api/precautions/search", params={"category": "General"}, timeout=5)
        ok = r.status_code == 200 and len(r.json()) >= 1
        prec_title = r.json()[0].get("title") if ok else ""
        record_result(11, "Search Precautions", "GET", "/api/precautions/search", r.status_code, 200, ok, f"Found precaution: {prec_title}")

        # 12. GET /api/wellness/search
        r = requests.get(f"{BASE_URL}/api/wellness/search", params={"category": "Exercise"}, timeout=5)
        ok = r.status_code == 200 and len(r.json()) >= 1
        well_title = r.json()[0].get("title") if ok else ""
        record_result(12, "Search Wellness Tips", "GET", "/api/wellness/search", r.status_code, 200, ok, f"Found tip: {well_title}")

        # 13. GET /api/hospitals/search
        r = requests.get(f"{BASE_URL}/api/hospitals/search", params={"city": "New York"}, timeout=5)
        ok = r.status_code == 200 and len(r.json()) >= 1
        hosp_name = r.json()[0].get("name") if ok else ""
        record_result(13, "Search Hospitals", "GET", "/api/hospitals/search", r.status_code, 200, ok, f"Found hospital: {hosp_name}")

    finally:
        # CLEANUP: Delete only the test records created for testing
        if created_user_id:
            import os, mysql.connector
            from dotenv import load_dotenv
            load_dotenv(r"D:\python_ml_project\.env")
            conn = mysql.connector.connect(
                host=os.getenv("MYSQL_HOST", "localhost"),
                port=int(os.getenv("MYSQL_PORT", "3306")),
                user=os.getenv("MYSQL_USER", "root"),
                password=os.getenv("MYSQL_PASSWORD", ""),
                database=os.getenv("MYSQL_DATABASE", "healthcare_db")
            )
            cur = conn.cursor()
            # Foreign keys have ON DELETE CASCADE, so deleting from users cleans up health_records
            cur.execute("DELETE FROM users WHERE user_id = %s", (created_user_id,))
            conn.commit()
            cur.close()
            conn.close()
            print(f"\n[CLEANUP] Deleted temporary test user {created_user_id} and associated child records.")

    # Summary
    passed = sum(1 for t in test_results if t["success"])
    total = len(test_results)
    print(f"\n=== TEST EXECUTION SUMMARY: {passed}/{total} PASSED ===")
    return passed == total


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
