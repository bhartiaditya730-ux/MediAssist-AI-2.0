# ML Model Comparison & Analytics — Pre-Implementation Audit

**Project:** MediAssist AI (`D:\python_ml_project`)  
**Scope:** Audit of existing datasets, preprocessing pipelines, serialized production models, feature contracts, evaluation metrics, and known dataset limitations prior to implementing the standalone ML Model Comparison & Experimentation Platform.

---

## 1. Existing Production ML Pipelines (`models/` & `models/model_registry.json`)

| Dataset Key | Production Model | Dataset File (Cleaned / Feature Table) | Dimensions (Train / Test) | Target Column | Feature Count & Order |
|---|---|---|---|---|---|
| `heart_disease` | `SVM (RBF)` (`CalibratedClassifierCV`) | `data/processed/heart_combined_clean.csv` (`heart_disease_combined.csv`) | 918 unique (734 / 184) | `num` (>0 $\rightarrow$ 1) | 13 (`age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal`) |
| `heart_disease_cleveland` | `SVM (RBF)` (`CalibratedClassifierCV`) | `data/processed/heart_cleveland_clean.csv` (`heart_disease_cleveland.csv`) | 303 (242 / 61) | `num` (>0 $\rightarrow$ 1) | 13 (`age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal`) |
| `diabetes_pima` | `LogisticRegression` | `data/processed/pima_diabetes_clean.csv` (`diabetes.csv`) | 768 (614 / 154) | `Outcome` (0/1) | 8 (`Pregnancies, Glucose, BloodPressure, SkinThickness, Insulin, BMI, DiabetesPedigreeFunction, Age`) |
| `liver_disease` | `RandomForestClassifier` (Balanced) | `data/processed/ilpd_liver_clean.csv` (`Indian Liver Patient Dataset (ILPD).csv`) | 570 unique (456 / 114) | `is_patient` (1 $\rightarrow$ 1, 2 $\rightarrow$ 0) | 10 (`age, gender, tot_bilirubin, direct_bilirubin, alkphos, sgpt, sgot, tot_proteins, albumin, ag_ratio`) |
| `kidney_disease` | `SVM (RBF)` (`CalibratedClassifierCV`) | `data/processed/kidney_ckd_clean.csv` (`new_model.csv`) | 400 (320 / 80) | `Class` (0/1) | 13 (`Bp, Sg, Al, Su, Rbc, Bu, Sc, Sod, Pot, Hemo, Wbcc, Rbcc, Htn`) |
| `nhanes_cardiometabolic` | `RandomForestClassifier` (Balanced) | `data/features/nhanes_2013_2014_adults.csv` | 5,581 (4,464 / 1,117) | `diabetes_risk` (0/1) | 8 (`RIDAGEYR, gender, BMXBMI, BMXWAIST, BPXSY1, BPXDI1, LBXTC, LBDHDD`) |

All 6 production models are serialized as Scikit-Learn `Pipeline(['preprocessor', 'classifier'])` in `models/<key>/model.joblib` alongside `metadata.json`. Production artifacts will **not** be overwritten by the experimentation module.

---

## 2. Dataset-Specific Audit & Known Limitations

1. **PIMA Diabetes (`diabetes.csv`):**
   - 768 records, 8 features.
   - Zero-coded missing measurements (`Insulin`: 374, `SkinThickness`: 227, `BloodPressure`: 35, `BMI`: 11, `Glucose`: 5) must be masked to `NaN` and imputed strictly inside training folds via `ColumnTransformer`.
2. **Heart Disease Combined (`heart_disease_combined.csv`):**
   - 920 raw rows $\rightarrow$ 918 unique rows after removing 2 exact duplicates; includes 303 Cleveland rows (`cleveland_exact_match=true`).
   - `chol=0` (172 rows across Switzerland/VA) and `trestbps=0` (1 row) are masked to `NaN` before training-fold imputation; `source` is excluded from predictive inputs to avoid source-cohort leakage, and duplicate removal prevents train/test overlap.
3. **ILPD Liver Disease (`Indian Liver Patient Dataset (ILPD).csv`):**
   - 583 raw rows $\rightarrow$ 570 unique rows after removing 13 duplicates; shifted CSV headers were verified and aligned to clinical units (`age, gender, tot_bilirubin, direct_bilirubin, alkphos, sgpt, sgot, tot_proteins, albumin, ag_ratio`); `is_patient` mapped `1 -> 1`, `2 -> 0`.
4. **Chronic Kidney Disease (`new_model.csv`):**
   - 400 rows, 13 features; `Htn=0.37` (2 rows) rounded to `0`.
   - **Critical Limitation:** The source CSV was pre-imputed with global column means before publication (e.g., `Sod=137.53` $\times 87$, `Wbcc=8406.0` $\times 106$). Original missing-value patterns cannot be recovered, so high test accuracy (`97.50%`) reflects pre-split upstream imputation.
5. **NHANES 2013–2014 (`nhanes_2013_2014_adults.csv`):**
   - Cycle 8 (`SDDSRVYR=8`) joined on unique `SEQN` across Demographic, Examination, Labs, and Questionnaire components, filtered to 5,581 adults ($\ge 20$).
   - `medications.csv` (20,194 rows / 10,175 unique `SEQN`) is excluded to prevent treatment/target leakage. Survey-weight adjustment is not applied in unweighted tabular classification (documented limitation).
6. **Cleveland Heart Disease (`heart_disease_cleveland.csv`):**
   - Small cohort (303 rows; 242 train / 61 test); high variance across folds requires careful CV standard deviation reporting alongside test scores.

---

## 3. Existing Infrastructure Integration Plan

- **Database (`healthcare_db`, MySQL port `3307`):** Add `ml_experiments`, `ml_experiment_metrics`, and `ml_experiment_parameters` with foreign keys and indexes, leaving all 11 existing tables (9 core + 2 chatbot) untouched.
- **Experiment Artifacts:** Store experimental model pipelines separately under `experiments/` (never modifying `models/`).
- **Backend & Frontend:** Add `backend/services/ml_comparison_service.py`, `backend/services/experiment_storage.py`, `backend/routes/ml_comparison.py`, and `frontend/pages/ml_comparison.py` (`📊 ML Model Comparison` in sidebar).
