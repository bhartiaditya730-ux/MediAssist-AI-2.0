# Old Dataset Dependency Report (Phase 0)

**Project:** AI-Based Healthcare Assistance and Disease Prediction System  
**Scan Date:** 2026-11-25  

---

## 1. Existing Datasets & Model Artifacts

### Active Datasets (`data/`)
- `data/diabetes.csv` (23,873 bytes) — PIMA Indian Diabetes (768 rows, 9 cols, target `Outcome`)
- `data/diabetes_prediction_dataset.csv` (3,810,356 bytes) — Large Clinical Diabetes (100,000 rows, 9 cols, target `diabetes`)
- `data/lungcancer.csv` (103,707 bytes) — Synthetic Lung Cancer Survey (3,000 rows, 16 cols, target `LUNG_CANCER`)
- `data/medical_insurance.csv` (55,628 bytes) — Medical Insurance Cost Regression (1,338 rows, 7 cols, target `charges`)

### Active Model Artifacts (`ml_models/`)
- `ml_models/diabetes_large/` (`model.joblib`, `baseline.joblib`, `metrics.json`, plots)
- `ml_models/diabetes_pima/` (`model.joblib`, `baseline.joblib`, `metrics.json`, plots)
- `ml_models/lung_cancer/` (`model.joblib`, `baseline.joblib`, `feature_mapping.json`, `metrics.json`, plots)
- `ml_models/medical_insurance/` (`model.joblib`, `baseline.joblib`, `metrics.json`, plots)
- `ml_models/comparison/` (comparison charts)

---

## 2. Source Code Dependencies on Old Datasets & Models

| File | Old Model / Dataset References | Old Feature / Target References | Impact During Migration |
| :--- | :--- | :--- | :--- |
| `backend/services/prediction_service.py` | `diabetes_large`, `diabetes_pima`, `lung_cancer`, `insurance`, `ml_models/` | `HbA1c_level`, `blood_glucose_level`, `smoking_history`, `Pregnancies`, `DiabetesPedigreeFunction`, 13 lung survey flags, `children`, `smoker`, `region` | Must be refactored to load new models from `models/` and enforce new feature contracts. |
| `backend/models.py` | `PredictionRequest` fields for old models | `HbA1c_level`, `blood_glucose_level`, `smoking_history`, `pregnancies`, `skin_thickness`, `insulin`, `diabetes_pedigree`, `children`, `smoker`, `region` | Update `PredictionRequest` / `PredictionResponse` to support Heart, Liver, Kidney, (and PIMA Diabetes if retained). |
| `backend/routes/prediction.py` | Calls `route_prediction`, `get_models_status` | Logs `predicted_disease`, `confidence`, `model_version` to MySQL `prediction_history` | Preserve MySQL logging contract; update routed prediction types. |
| `frontend/pages/disease_prediction.py` | 4 Tabs (`Clinical 100k`, `PIMA`, `Lung Cancer`, `Insurance`) | Old form fields (`HbA1c`, 13 lung checkboxes, US insurance region, etc.) | Rebuild UI tabs for Heart Disease, Liver Disease, Kidney Disease, (PIMA Diabetes), and Pending notices for Obesity & Blood Cell Cancer. |
| `ml_models/train_*.py` | `train_pima.py`, `train_diabetes_large.py`, `train_lung_cancer.py`, `train_insurance.py`, `train_all.py` | Hardcoded paths to `data/*.csv` and `ml_models/*` | Replace with new modular training scripts targeting `data/raw/` and `models/`. |
| `test_*.py` | `test_api_endpoints.py`, `test_audit_validation.py`, `test_frontend_integration.py`, `test_live_fullstack_audit.py`, `test_phase4_e2e.py`, `test_prediction_live.py` | Test payloads using `diabetes_large`, `lung_cancer`, `insurance`, `HbA1c_level` | Update test suites to validate new models and feature contracts while keeping regression tests for auth, health records, and educational tables. |
| `database/healthcare_database.sql` | **None** | Generic schema (`users`, `patient_profiles`, `health_records`, `prediction_history`, `disease_information`, `medicine_information`, `health_precautions`, `wellness_guidance`, `hospitals`) | **No schema changes needed.** Existing MySQL tables are dataset-agnostic. |
| Unrelated App Modules | `backend/routes/{users,health,medicines,precautions,wellness,hospitals}.py`, `frontend/pages/{home,register,login,health_information,dashboard,medicine_information,precautions,wellness,hospitals}.py` | None | **Preserve untouched.** |
