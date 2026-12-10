# Final Dataset Inventory

**Project:** AI-Based Healthcare Assistance and Disease Prediction System  
**Date:** 2026-11-25  

## 1. Active Raw Datasets (`data/raw/`)

| Dataset | Rows x Cols | Target | Status | Role |
| :--- | :---: | :--- | :--- | :--- |
| `heart_disease_combined.csv` | 920 x 15 | `target` (0/1) | Active | Multi-cohort Heart Disease (`cleveland`, `hungarian`, `va`, `switzerland`) |
| `heart_disease_cleveland.csv` | 303 x 14 | `target` (0/1) | Active | Clean Cleveland Heart Disease cohort |
| `diabetes.csv` | 768 x 9 | `Outcome` (0/1) | Active | PIMA Indians Diabetes (retained & rebuilt leakage-free) |
| `Indian Liver Patient Dataset (ILPD).csv` | 583 x 11 | `is_patient` (1/2) | Active | Liver disease screening (column-shift fixed) |
| `new_model.csv` | 400 x 14 | `Class` (0/1) | Active | Chronic Kidney Disease (pre-imputed caveat documented) |
| `demographic.csv`, `examination.csv`, `labs.csv`, `diet.csv`, `questionnaire.csv`, `medications.csv` | 9,813–20,194 | `SEQN` (Cycle 8) | Active | NHANES 2013–2014 (`medications.csv` excluded from ML features to prevent leakage) |

## 2. Processed & Engineered Datasets
- `data/processed/heart_cleveland_clean.csv` (303 x 14)
- `data/processed/heart_combined_clean.csv` (918 x 14 — 2 duplicates dropped, `chol=0` & `trestbps=0` masked to `NaN`, `source` dropped)
- `data/processed/pima_diabetes_clean.csv` (768 x 9 — biological zeros masked to `NaN`)
- `data/processed/ilpd_liver_clean.csv` (570 x 12 — 13 duplicates dropped, shifted headers corrected, binary `gender` & `target`)
- `data/processed/kidney_ckd_clean.csv` (400 x 14 — `Htn` 0.37 rounded to 0)
- `data/features/nhanes_2013_2014_adults.csv` (5,581 x 13 — Cycle 8 adults $\ge 20$ joined on `SEQN`)

## 3. Archived Obsolete Datasets (`data/archive/`)
- `diabetes_prediction_dataset.csv`
- `lungcancer.csv`
- `medical_insurance.csv`

## 4. Pending Datasets (Missing Companion Data)
- **Obesity Level Classification:** `obesity-level-classification-with-99-accuracy.ipynb` present, `ObesityDataSet_raw_and_data_sinthetic.csv` missing.
- **Blood Cell Cancer Classification:** `blood-cell-cancer-detection.ipynb` present, `bloodcells_dataset/` image directory missing.
