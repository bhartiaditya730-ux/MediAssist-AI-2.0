# Final Project Audit Report

**Project:** AI-Based Healthcare Assistance and Disease Prediction System (`D:\python_ml_project`)  
**Audit Date:** 2026-11-25  
**Scope:** End-to-end verification across Machine Learning, FastAPI Backend, Streamlit Frontend, MySQL Database, Security, Documentation, and Automated Testing.

---

## 1. Completed Features

- **Machine Learning Pipelines (`models/`):**
  - 6 validated Scikit-Learn `Pipeline(['preprocessor', 'classifier'])` models serialized as `model.joblib` with `metadata.json` and `models/model_registry.json`:
    1. `heart_disease` (`heart_disease_combined.csv` — 918 unique rows, 13 features, `SVM (RBF)` via `CalibratedClassifierCV`, Test Acc `0.7989`, Test F1 `0.8279`, ROC-AUC `0.8894`).
    2. `heart_disease_cleveland` (`heart_disease_cleveland.csv` — 303 rows, 13 features, `SVM (RBF)` via `CalibratedClassifierCV`, Test Acc `0.8525`, Test F1 `0.8475`, ROC-AUC `0.9448`).
    3. `diabetes_pima` (`diabetes.csv` — 768 rows, 8 features, `LogisticRegression` with leakage-free zero masking & median imputation inside CV/train folds, Test Acc `0.7078`, Test F1 `0.5455`, ROC-AUC `0.8130`).
    4. `liver_disease` (`Indian Liver Patient Dataset (ILPD).csv` — 570 deduplicated rows, 10 features with corrected header alignment, `RandomForestClassifier` Balanced, Test Acc `0.7018`, Test F1 `0.7671`, ROC-AUC `0.7890`).
    5. `kidney_disease` (`new_model.csv` — 400 rows, 13 features, `SVM (RBF)` via `CalibratedClassifierCV`, Test Acc `0.9750`, Test F1 `0.9796`, ROC-AUC `0.9973`).
    6. `nhanes_cardiometabolic` (NHANES Cycle 8 adults $\ge 20$ joined on `SEQN` — 5,581 rows, 8 features, `RandomForestClassifier` Balanced, Test Acc `0.7144`, Test F1 `0.4413`, ROC-AUC `0.8005`).
- **FastAPI Backend (`backend/`):**
  - Modular routers for `/api/users`, `/api/health`, `/api/prediction`, `/api/medicines`, `/api/precautions`, `/api/wellness`, `/api/hospitals`.
  - Strict Pydantic validation, HTTP `422`/`404` error handling, HTTP `503` guard for pending models, and MySQL `prediction_history` persistence.
- **Streamlit SaaS Frontend (`frontend/`):**
  - Reusable component library (`frontend/components/`) with consistent `#2196F3` / `#1976D2` / `#EAF4FF` / `#F7F9FC` theme, active-highlighted sidebar, Plotly charts, `st.form()` clinical inputs, `st.dialog()` medicine details, CSV export, and zero deprecation warnings.
- **MySQL 8.0 Database (`database/`):**
  - 9 normalized tables (`users`, `patient_profiles`, `health_records`, `prediction_history`, `disease_information`, `medicine_information`, `health_precautions`, `wellness_guidance`, `hospitals`) with foreign keys linking `health_records`, `patient_profiles`, and `prediction_history` to `users.user_id`.

---

## 2. Verified Features

- **ML Feature Contracts & Serialization:** `scripts/verify_ml_lifecycle.py` (exit `0`) confirmed every `models/*/model.joblib` loads, exposes `['preprocessor', 'classifier']`, and matches `feature_names_in_ == meta['feature_order']`. No obsolete `ml_models/` references exist in `backend/`.
- **Database Integrity:** Direct MySQL inspection confirmed all 9 tables (`disease_information`: 5, `health_precautions`: 6, `health_records`: 0, `hospitals`: 5, `medicine_information`: 5, `patient_profiles`: 0, `prediction_history`: 27, `users`: 3, `wellness_guidance`: 5) and all 3 foreign-key constraints.
- **Security Controls:**
  - `backend/services/auth.py` uses `bcrypt.hashpw` with per-password random salt and `bcrypt.checkpw` (plaintext passwords never stored).
  - All SQL queries in `backend/routes/*.py` use parameterized `%s` placeholders via `execute_query` / `execute_update`.
  - Protected frontend pages (`dashboard.py`, `disease_prediction.py`, `health_information.py`) enforce `st.session_state.get("user_id")` before rendering or submitting data.
  - Database credentials are read from `.env` and not hardcoded in API responses or frontend code.
- **Frontend & Deprecation Cleanup:** Replaced `use_container_width=True` with `width="stretch"` across 10 `frontend/` files; all 11 Streamlit entrypoints pass `AppTest` with zero exceptions and zero deprecation warnings.

---

## 3. Partially Completed Features

- **Live Browser Visual Verification:** Automated Chrome DevTools inspection at `http://localhost:8501` could not connect because Chrome remote debugging (`DevToolsActivePort`) was disabled in the local browser environment. Layout, responsiveness, and rendering were instead verified via Streamlit `AppTest` (11/11), HTTP `200` checks, and CSS media-query inspection.

---

## 4. Pending Features

- **Obesity Level Classification (`obesity_classification`):** Remains **PENDING** (HTTP `503` guard active; disabled in UI) because `ObesityDataSet_raw_and_data_sinthetic.csv` was not present in `data/incoming/` or `Datasets_1.zip`.
- **Blood Cell Cancer Image Classification (`blood_cell_cancer`):** Remains **PENDING** (HTTP `503` guard active; disabled in UI) because `bloodcells_dataset/` was not present in `data/incoming/` or `Datasets_1.zip`.

---

## 5. Known Limitations

1. **Academic Decision-Support Only:** None of the models are clinically certified or intended for medical diagnosis.
2. **Kidney Disease Pre-Imputation Caveat:** `new_model.csv` was pre-imputed with global column means before publication, which inflates test metrics (`97.50%` accuracy / `0.9973` ROC-AUC).
3. **Tree-Model Overfitting on Small Cohorts:** Random Forest (`liver_disease` train-vs-CV F1 gap `+0.1422`; `nhanes_cardiometabolic` `+0.1525`) exhibits moderate overfitting compared to linear/kernel baselines.
4. **Demo Hospital Directory:** Records in `hospitals` are sample demonstration entries, clearly labeled `DEMO DATA` in the UI.

---

## 6. Actual Test Results (Latest Run)

| Check / Suite | Scope | Result |
|---|---|---|
| `scripts/verify_ml_lifecycle.py` | All 6 active models, feature contracts, CV/train/test metrics | **PASS** (exit `0`) |
| `AppTest` (Online, 11 entrypoints) | `app.py` + all 10 `frontend/pages/*.py` | **11/11 PASS** (0 warnings, 0 exceptions) |
| `AppTest` (Offline Backend Simulation) | `BACKEND_URL=http://127.0.0.1:59999` across 11 entrypoints | **11/11 PASS** (graceful error handling) |
| `AppTest` (Form Validation) | Empty-submit validation on `login.py`, `register.py`, `hospitals.py` | **3/3 PASS** |
| `test_new_lifecycle_e2e.py` | Full-stack FastAPI + Streamlit + MySQL + all 6 ML predictions + 503/422/404 guards | **15/15 PASS** |
| `test_email_validator.py` | `EmailStr` and `UserRegister` schema validation | **4/4 PASS** |
| MySQL Schema & FK Verification | 9 tables & 3 foreign keys via `backend.database.execute_query` | **PASS** |

---

## 7. Local Startup Commands

Run in two separate PowerShell terminals from `D:\python_ml_project`:

**Terminal 1 — FastAPI Backend (Port 8000):**
```powershell
.\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2 — Streamlit Frontend (Port 8501):**
```powershell
.\venv\Scripts\python.exe -m streamlit run frontend\app.py --server.address 127.0.0.1 --server.port 8501
```

Then open `http://localhost:8501` in your browser (FastAPI docs at `http://127.0.0.1:8000/api/docs`).

