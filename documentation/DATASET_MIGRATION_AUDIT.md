# Dataset Migration Audit & Plan (Phase 0 & Phase 1)

**Project:** AI-Based Healthcare Assistance and Disease Prediction System  
**Directory:** `D:\python_ml_project`  
**Audit Date:** 2026-11-25  
**Status:** **AWAITING USER APPROVAL BEFORE ARCHIVAL & RETRAINING**  

---

## 1. Executive Summary

This audit inspects the existing codebase, active datasets, serialized ML models, and newly collected datasets/notebooks in `data/incoming/` (sourced from `C:\Users\Aditya\Downloads`).

### Key Findings
- **Backup Created (Non-Destructive):** Existing `.env`, `requirements.txt`, `data/*.csv`, `ml_models/*`, and key backend/frontend prediction modules have been backed up to `backups/pre_migration_backup/`.
- **Incoming Files Staged:** All **10 expected CSV datasets** and **3 expected Jupyter notebooks** were located in `C:\Users\Aditya\Downloads` and copied (non-destructively) to `data/incoming/`.
- **Ready Tabular Datasets:** Heart Disease (`heart_disease_combined.csv`, `heart_disease_cleveland.csv`), Liver Disease (`Indian Liver Patient Dataset (ILPD).csv`), Kidney Disease (`new_model.csv`), and NHANES 2013–2014 survey components (`demographic.csv`, `examination.csv`, `labs.csv`, `diet.csv`, `questionnaire.csv`, `medications.csv`).
- **Missing Companion Datasets for Notebooks:**
  - `obesity-level-classification-with-99-accuracy.ipynb` requires `ObesityDataSet_raw_and_data_sinthetic.csv` (**NOT FOUND** — pipeline must remain **PENDING**).
  - `blood-cell-cancer-detection.ipynb` requires the `bloodcells_dataset/` image directory (**NOT FOUND** — CV pipeline must remain **PENDING**).
  - `pima-indians-diabetes.ipynb` requires `diabetes.csv` (already present in `data/diabetes.csv` and `C:\Users\Aditya\Downloads\diabetes.csv`). Note: the notebook contains target leakage in its median imputation cell; we will rebuild it with a leakage-safe `Pipeline` if `diabetes.csv` is retained.

---

## 2. Classification of Existing Datasets

| Existing File | Size | Current Status | Proposed Migration Action | Rationale |
| :--- | :--- | :--- | :--- | :--- |
| `data/diabetes_prediction_dataset.csv` | 3.81 MB | Active (`diabetes_large`) | **Archive** $\rightarrow$ `data/archive/` | Replaced by new multi-disease dataset suite (or retain only if explicitly requested). |
| `data/lungcancer.csv` | 103.7 KB | Active (`lung_cancer`) | **Archive** $\rightarrow$ `data/archive/` | Previously audited as synthetic noise (~51% accuracy); replaced by new datasets. |
| `data/medical_insurance.csv` | 55.6 KB | Active (`medical_insurance`) | **Archive** $\rightarrow$ `data/archive/` | Cost regression dataset outside the new clinical disease prediction scope. |
| `data/diabetes.csv` | 23.9 KB | Active (`diabetes_pima`) | **Conditional: Retain for PIMA Pipeline OR Archive** | Required by `pima-indians-diabetes.ipynb` (Phase 3B). Recommend retaining in `data/raw/` for PIMA retraining without leakage, or archiving if PIMA is also replaced. |

---

## 3. Proposed New Directory & Artifact Structure

Upon approval, the project will be organized as follows:
- `data/incoming/` — Staged incoming files (already populated).
- `data/raw/` — Immutable copies of active raw datasets.
- `data/processed/` — Cleaned datasets (deduplicated, encoding-fixed).
- `data/features/` — Feature-engineered datasets (e.g., NHANES joined analytical cohort).
- `data/archive/` — Obsolete datasets (`lungcancer.csv`, `medical_insurance.csv`, `diabetes_prediction_dataset.csv`, and optionally `diabetes.csv`).
- `models/` — Newly trained, validated scikit-learn `Pipeline` + `ColumnTransformer` artifacts with metadata & feature contracts (replacing `ml_models/` references in active code; old `ml_models/` archived).
- `reports/figures/` — EDA and model evaluation visualizations.

---

## 4. Proposed Prediction Tasks (Phase 3–8)

1. **Heart Disease Prediction (Ready):** Using `heart_disease_combined.csv` (920 rows) and `heart_disease_cleveland.csv` (303 rows). Will verify Cleveland overlap inside Combined, compare Cleveland-only vs Combined-cleaned, and train Logistic Regression, Decision Tree, Random Forest, SVM, KNN, and Gradient Boosting.
2. **Liver Disease Prediction (Ready):** Using `Indian Liver Patient Dataset (ILPD).csv` (583 rows). Will address header-shift anomaly, encode gender, handle 4 missing `alkphos`/`ag_ratio` values, handle `is_patient` (`1` vs `2`) imbalance, and compare classifiers.
3. **Kidney Disease (CKD) Prediction (Ready):** Using `new_model.csv` (400 rows, 14 columns, `Class`). Will validate clinical ranges for `Bp, Sg, Al, Su, Rbc, Bu, Sc, Sod, Pot, Hemo, Wbcc, Rbcc, Htn` and train leakage-safe classifiers.
4. **NHANES 2013–2014 Analysis / Prediction (Ready for EDA & Target Scoping):** Join `demographic.csv`, `examination.csv`, `labs.csv`, `diet.csv`, `questionnaire.csv` on `SEQN` (keeping `medications.csv` separate from prediction features to avoid target leakage). Establish a scientifically defensible task (or analytical pipeline) before modeling.
5. **PIMA Diabetes Retraining (Ready if `diabetes.csv` is retained):** Rebuild using `pima-indians-diabetes.ipynb` methodology **without** its target-grouped full-dataset imputation leakage.
6. **Obesity Level Classification (Pending):** Awaiting `ObesityDataSet_raw_and_data_sinthetic.csv`.
7. **Blood Cell Cancer Image Classification (Pending):** Awaiting `bloodcells_dataset/` image directory.

---

## 5. Proposed Application Changes (After Model Training)

- Update `backend/models.py`, `backend/services/prediction_service.py`, and `backend/routes/prediction.py` to load new models from `models/` with strict feature contracts (Heart Disease, Liver Disease, Kidney Disease, and PIMA Diabetes if retained), marking missing-dataset tasks (Obesity, Blood Cell Cancer) as **Unavailable / Pending**.
- Update `frontend/pages/disease_prediction.py` with dedicated, validated tabs matching each new model's exact feature contract and educational disclaimers.
- Preserve existing MySQL `healthcare_db` schema (9 tables), auth, health records, medicines, precautions, wellness, hospitals, and dashboard.
