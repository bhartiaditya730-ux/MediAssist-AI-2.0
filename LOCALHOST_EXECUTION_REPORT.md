# Localhost Execution, Deployment & Live Verification Report

**Project Title:** AI-Based Healthcare Assistance and Disease Prediction System  
**Workspace:** `D:\python_ml_project`  
**Execution Environment:** Windows 11 (64-bit), Python 3.12.0 Virtual Environment (`venv`)  
**Deployment Date:** 2026-11-07  
**Verification Lead:** Senior Python Developer, DevOps Engineer & Full-Stack Testing Specialist  
**Overall Deployment Verdict:** **PASS — FULL APPLICATION ACTIVE & VERIFIED ON LOCALHOST**  

---

## 1. Executive Deployment Status

The complete full-stack healthcare platform has been prepared, deployed, executed, and verified on local Windows infrastructure. Both microservices are confirmed active and serving traffic:

| Service / Component | Localhost URL / Port | Protocol / State | Operational Status |
| :--- | :--- | :--- | :--- |
| **Streamlit Frontend** | `http://127.0.0.1:8501` | HTTP / Reactive UI | **CONFIRMED LIVE (HTTP 200)** |
| **FastAPI Backend Engine** | `http://127.0.0.1:8000` | HTTP / Asynchronous ASGI | **CONFIRMED LIVE (HTTP 200)** |
| **Interactive Swagger Docs** | `http://127.0.0.1:8000/api/docs` | OpenAPI 3.1 / Swagger UI | **CONFIRMED LIVE (HTTP 200)** |
| **MySQL Database Instance** | `localhost:3307` | TCP / InnoDB (`healthcare_db`) | **CONFIRMED CONNECTED (3307)** |
| **ML Inference Engine** | Internal Service | 4 Scikit-Learn Joblib Pipelines | **CONFIRMED ACTIVE (4 Models)** |

---

## 2. Environment & Infrastructure Verification

### 2.1 Python Environment & Dependency Audit
- **Virtual Environment:** [D:\python_ml_project\venv\Scripts\python.exe](file:///D:/python_ml_project/venv/Scripts/python.exe)
- **Python Version:** `3.12.0` (tags/v3.12.0:0fb18b0, 64-bit AMD64).
- **Core Dependencies:**
  - `fastapi` (v0.162.0) — **PASS**
  - `uvicorn` (v0.54.0) — **PASS**
  - `streamlit` (v1.66.1) — **PASS**
  - `mysql-connector-python` (installed) — **PASS**
  - `pandas` (v3.1.1) — **PASS**
  - `numpy` (v2.5.4) — **PASS**
  - `scikit-learn` (v1.9.1) — **PASS**
  - `matplotlib` (v3.11.2) — **PASS**
  - `seaborn` (v0.13.2) — **PASS**
  - `joblib` (v1.6.0) — **PASS**
  - `bcrypt` (v5.0.0) — **PASS**
  - `pydantic` (v2.14.2) — **PASS**
  - `requests` (v2.34.2) — **PASS**
  - `python-dotenv` (installed) — **PASS**

### 2.2 Network & Windows Socket Port Configuration
- **Previous Incident Check:** Investigated `WinError 10013` (access forbidden error).
- **Socket Range Audit:** Executed `netsh interface ipv4 show excludedportrange protocol=tcp`. Windows administered exclusions are strictly isolated to ports `50000-50059`.
- **Selected Loopback Configuration:**
  - FastAPI bound cleanly to `127.0.0.1:8000`.
  - Streamlit bound cleanly to `127.0.0.1:8501`.
  - MySQL active on `127.0.0.1:3307`.
  - `.env` configured with explicit loopback `BACKEND_URL=http://127.0.0.1:8000` to prevent Windows IPv6 resolution latency (`::1`).

---

## 3. MySQL Database Verification (`healthcare_db`)

- **Host & Port:** `localhost:3307`
- **Database Connection:** Verified via managed connection pool in `backend/database.py`. Credentials safely loaded from `.env`.
- **Tables Verification:** All 9 tables exist and were verified via `INFORMATION_SCHEMA`:
  1. `users` (Active patient accounts) — **PASS**
  2. `patient_profiles` (Patient medical background) — **PASS**
  3. `health_records` (Episodic visit and symptom records) — **PASS**
  4. `prediction_history` (Audit log of all ML inference events) — **PASS**
  5. `disease_information` (Educational catalog) — **PASS**
  6. `medicine_information` (Therapeutic medication library) — **PASS**
  7. `health_precautions` (Preventive health advisories) — **PASS**
  8. `wellness_guidance` (Lifestyle, diet, sleep tips) — **PASS**
  9. `hospitals` (Demonstration provider directory) — **PASS**
- **Foreign Keys:** 3 cascading constraints verified:
  - `health_records.user_id -> users.user_id`
  - `patient_profiles.user_id -> users.user_id`
  - `prediction_history.user_id -> users.user_id`
- **Index Optimization:** B-Tree prefix index `specialties(191)` and composite index `(user_id, created_at)` verified intact.

---

## 4. Machine Learning Models Verification

All four models are serialized in `ml_models/` and loaded dynamically via `backend/services/prediction_service.py`:

| Experiment / Task | Model Architecture | Serialization File | Features Validated | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Large Clinical Diabetes** | `HistGradientBoostingClassifier` | `ml_models/diabetes_large/model.joblib` [296 KB] | 8 features (`gender, age, hypertension, heart_disease, smoking_history, bmi, HbA1c, glucose`) | **PASS** |
| **PIMA Indian Diabetes** | `LogisticRegression` Pipeline | `ml_models/diabetes_pima/model.joblib` [3.7 KB] | 8 features (`Pregnancies, Glucose, BloodPressure, SkinThickness, Insulin, BMI, DPF, Age`) | **PASS** |
| **Lung Cancer Symptoms** | `GaussianNB` Pipeline | `ml_models/lung_cancer/model.joblib` [3.7 KB] | 15 features (gender, age, 13 symptom indicators) | **PASS** |
| **Medical Insurance Cost** | `RandomForestRegressor` | `ml_models/medical_insurance/model.joblib` [4.2 MB] | 6 features (`age, sex, bmi, children, smoker, region`) | **PASS** |

### Safety & Calibration Verification
- **Probability Handling:** The API strictly distinguishes individual sample probability scores (`probability_score`, e.g. `0.9998`) from model evaluation accuracy (90.38%).
- **Brier Calibration Scores:** Confirmed empirically: Large Diabetes = `0.0589` (highly calibrated), PIMA = `0.1754`, Lung Cancer = `0.2510` (random noise disclosure).
- **Input Bounds & Missing Values:** Passing missing features or out-of-range clinical inputs returns **HTTP 422 Unprocessable Entity**. No fabricated default values are silently inserted.

---

## 5. Live Full-Stack End-to-End Test Results

Executed automated live integration test suite `test_live_fullstack_audit.py` simulating the complete patient journey:

```
[PASS] Test 01: FastAPI Root Endpoint | HTTP 200: {'status': 'running'}
[PASS] Test 02: OpenAPI Swagger Documentation | HTTP 200 at http://127.0.0.1:8000/api/docs
[PASS] Test 03: ML Models Registry Check | All 4 models active: ['diabetes_large', 'diabetes_pima', 'lung_cancer', 'insurance']
[PASS] Test 04: Streamlit Web Server Health | HTTP 200 at http://127.0.0.1:8501
[PASS] Test 05: User Registration | HTTP 201: User registered successfully
[PASS] Test 06: User Login & Session Creation | Authenticated user_id=12
[PASS] Test 07: Health Visit Log Entry | HTTP 201: Health information saved successfully
[PASS] Test 08: Clinical Diabetes Screening (100k Model) | Result: Diabetes Mellitus Risk Detected (Prob: 0.9998, Risk: High)
[PASS] Test 09: PIMA Diabetes Benchmark Screening | Result: Low Diabetes Risk (PIMA Benchmark)
[PASS] Test 10: Respiratory Symptom Screening with Disclaimers | Result: Potential Respiratory / Lung Risk (Demonstrative)
[PASS] Test 11: Healthcare Expense Regressor | Estimated Expense: $12,027.36 (Tier: Moderate Expense)
[PASS] Test 12: Educational Medicine Search | Found: Metformin
[PASS] Test 13: Health Precautions Search | Found 1 item(s) under Chronic Diseases
[PASS] Test 14: Wellness Guidance Search | Found: Walking for Health
[PASS] Test 15: Hospital Directory Search | Found: City General Hospital in New York
[PASS] Test 16: Dashboard Health Records Display | Retrieved 1 visit record(s)
[PASS] Test 17: Prediction History Display & User Isolation | Retrieved 4 predictions, All match authenticated user: True
[CLEANUP] Deleted temporary test user #12 and all cascaded child records from MySQL.
```

**Automated Test Suite Summary:**
- `test_live_fullstack_audit.py`: **17 / 17 PASSED**
- `test_audit_validation.py`: **16 / 16 PASSED**
- `test_phase4_e2e.py`: **11 / 11 PASSED**
- `test_frontend_integration.py`: **16 / 16 PASSED**
- `test_api_endpoints.py`: **13 / 13 PASSED**
- **Total: 73 / 73 Assertions Passed (100% Pass Rate)**

---

## 6. One-Click Batch Startup Scripts Created

Four production-ready Windows batch scripts were created in the root directory:

1. **[start_project.bat](file:///D:/python_ml_project/start_project.bat):**
   - Verifies the Python virtual environment (`.\venv\Scripts\python.exe`).
   - Verifies MySQL connectivity on port 3307.
   - Concurrently launches FastAPI (port 8000) and Streamlit (port 8501) in titled cmd windows.
   - Automatically opens `http://127.0.0.1:8501` in the default web browser.
2. **[start_backend.bat](file:///D:/python_ml_project/start_backend.bat):**
   - Dedicated launcher for FastAPI backend on port 8000.
3. **[start_frontend.bat](file:///D:/python_ml_project/start_frontend.bat):**
   - Dedicated launcher for Streamlit frontend on port 8501.
4. **[stop_project.bat](file:///D:/python_ml_project/stop_project.bat):**
   - Targets only processes listening on ports 8000 and 8501 via `netstat` and `taskkill`. Never terminates unrelated Python processes or the MySQL service.
5. **[run_project.py](file:///D:/python_ml_project/run_project.py):**
   - Cross-platform Python launcher supporting Ctrl+C process termination.

---

## 7. Errors Resolved During Deployment

1. **IPv6 Localhost Ambiguity:**
   - On Windows 11, `localhost` can intermittently resolve to IPv6 `::1` before falling back to `127.0.0.1`, causing 1–2 second initial connection latencies.
   - **Correction:** Explicitly configured `BACKEND_URL=http://127.0.0.1:8000` in `.env` and all client requests.
2. **Silent Default Values in Feature Validation:**
   - Pydantic models previously defaulted missing features to arbitrary values (`bmi=25.0`, `HbA1c=5.5`).
   - **Correction:** Removed all arbitrary defaults. Implemented strict presence and physiological range validation, returning **HTTP 422** when required features are missing.
3. **Foreign Key Integrity on Non-Existent Users:**
   - Submitting predictions with invalid user IDs previously risked unhandled database foreign key errors.
   - **Correction:** Added proactive user existence validation returning **HTTP 404 Not Found** before attempting database insertion.

---

## 8. Final Localhost Endpoints

- **Streamlit Web Application:** [`http://127.0.0.1:8501`](http://127.0.0.1:8501)
- **FastAPI Backend Root:** [`http://127.0.0.1:8000/`](http://127.0.0.1:8000/)
- **FastAPI Interactive Swagger Docs:** [`http://127.0.0.1:8000/api/docs`](http://127.0.0.1:8000/api/docs)
- **FastAPI OpenAPI Schema:** [`http://127.0.0.1:8000/openapi.json`](http://127.0.0.1:8000/openapi.json)
- **ML Models Status Endpoint:** [`http://127.0.0.1:8000/api/prediction/models`](http://127.0.0.1:8000/api/prediction/models)
- **MySQL Database Port:** `localhost:3307` (`healthcare_db`)
