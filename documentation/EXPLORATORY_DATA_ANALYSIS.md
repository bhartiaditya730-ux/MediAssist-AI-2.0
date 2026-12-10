# Phase 2: Master Exploratory Data Analysis (EDA) Summary

**Project:** AI-Based Healthcare Assistance and Disease Prediction System  
**Date:** 2026-11-25  
**Visualizations Directory:** `reports/figures/` (29 figures generated)  
**Machine-Readable Summary:** `reports/phase2_eda_summary.json`  

---

## 1. Executive Summary & Dataset Approval Matrix

| Dataset / Group | Shape (Rows x Cols) | Target Variable | Key Quality Findings | Phase 3/4 Approval Status |
| :--- | :---: | :--- | :--- | :--- |
| **Heart Disease Combined** (`heart_disease_combined.csv`) | 920 x 15 | `target` (`0`: 411, `1`: 509) | Includes all 303 Cleveland rows (`exact_match=True`). 2 exact duplicates. Heavy missingness in `ca` (66.4%), `thal` (52.8%), `slope` (33.6%), plus hidden `chol=0` in Switzerland (123/123) & VA (49/200). | **APPROVED** (Compare Cleveland-only vs Combined-cleaned) |
| **Heart Disease Cleveland** (`heart_disease_cleveland.csv`) | 303 x 14 | `target` (`0`: 164, `1`: 139) | Very clean (only 6 missing values in `ca`/`thal`, 0 zero-cholesterol). | **APPROVED** |
| **PIMA Diabetes** (`diabetes.csv`) | 768 x 9 | `Outcome` (`0`: 500, `1`: 268) | 0 explicit NaNs, 0 duplicates, but 5 physiological features contain invalid zeros (`Insulin`: 48.7%, `SkinThickness`: 29.6%). Reference notebook has target leakage in Cell 14. | **APPROVED** (Rebuild leakage-safe) |
| **Liver Disease** (`Indian Liver Patient Dataset (ILPD).csv`) | 583 x 11 | `is_patient` (`1`: 416, `2`: 167) | **Header-shift defect detected:** `tot_proteins`..`alkphos` labels are shifted relative to clinical values! 13 duplicates, 4 missing values. | **APPROVED** (Fix column alignment in Phase 4) |
| **Kidney Disease** (`new_model.csv`) | 400 x 14 | `Class` (`1`: 250, `0`: 150) | 0 NaNs, 0 duplicates. **Pre-imputed dataset:** exact global means (`Sod=137.53`, `Wbcc=8406.0`, `Htn=0.37`) appear dozens of times; introduces mild pre-split leakage. | **APPROVED WITH CAVEAT** (Document pre-imputation limitation) |
| **NHANES 2013–2014** (6 CSVs) | 9,813–20,194 | `SEQN` join (`Cycle 8`) | 9,813 overlapping `SEQN` across all 6 components. Special codes `7`/`9` (`Refused`/`Don't know`). `medications.csv` is many-to-one (`latin1`) & leaks diagnoses. | **APPROVED** (Exploratory/defensible cardiometabolic pipeline without medication leakage) |
| **Obesity Classification** | Missing CSV | `NObeyesdad` | `ObesityDataSet_raw_and_data_sinthetic.csv` not in `data/incoming/`. | **PENDING** |
| **Blood Cell Cancer** | Missing Images | Multi-class cell images | `bloodcells_dataset/` image folder not in `data/incoming/`. | **PENDING** |

---

## 2. Detailed Dataset EDA Reports

- **[Heart Disease EDA Report](file:///D:/python_ml_project/documentation/EDA_HEART_DISEASE.md)**
- **[PIMA Diabetes EDA Report](file:///D:/python_ml_project/documentation/EDA_PIMA_DIABETES.md)**
- **[ILPD Liver Disease EDA Report](file:///D:/python_ml_project/documentation/EDA_ILPD_LIVER.md)**
- **[Chronic Kidney Disease EDA Report](file:///D:/python_ml_project/documentation/EDA_KIDNEY_CKD.md)**
- **[NHANES 2013–2014 EDA Report](file:///D:/python_ml_project/documentation/EDA_NHANES.md)**
