# Data Preprocessing & Feature Engineering Report

**Pipeline Script:** `scripts/run_ml_lifecycle.py`  
**Random Seed:** `42` (Stratified 80/20 Train/Test Split)  

## 1. Preprocessing Decisions by Dataset

1. **Heart Disease (`heart_disease_combined.csv` & `heart_disease_cleveland.csv`):**
   - Dropped 2 exact duplicates in Combined (920 $\rightarrow$ 918).
   - Masked biologically impossible `chol = 0` (172 rows) and `trestbps = 0` (1 row) to `NaN`.
   - Dropped `source` column before modeling to prevent cohort-source leakage.
   - Inside `Pipeline`: `SimpleImputer(strategy='median')` + `StandardScaler()` fitted strictly on `X_train`.
2. **PIMA Diabetes (`diabetes.csv`):**
   - Replaced `pima-indians-diabetes.ipynb` Cell 14 leakage (`groupby('Outcome')` median on full data) with `NaN` masking on `Glucose, BloodPressure, SkinThickness, Insulin, BMI` followed by `SimpleImputer(strategy='median')` + `StandardScaler()` strictly inside training folds.
3. **Liver Disease (`Indian Liver Patient Dataset (ILPD).csv`):**
   - **Header-Shift Correction:** Renamed CSV `tot_proteins` $\rightarrow$ `alkphos`, `albumin` $\rightarrow$ `sgpt`, `ag_ratio` $\rightarrow$ `sgot`, `sgpt` $\rightarrow$ `tot_proteins`, `sgot` $\rightarrow$ `albumin`, `alkphos` $\rightarrow$ `ag_ratio`.
   - Removed 13 exact duplicates (583 $\rightarrow$ 570).
   - Mapped `gender` (`Male` $\rightarrow$ 1, `Female` $\rightarrow$ 0) and `is_patient` (`1` $\rightarrow$ 1, `2` $\rightarrow$ 0).
   - Imputed 4 missing `ag_ratio` values inside `Pipeline` + `class_weight='balanced'`.
4. **Kidney Disease (`new_model.csv`):**
   - Cleaned pre-imputed `Htn` mean artifact (`0.37` $\rightarrow$ `0`).
   - Documented pre-imputation caveat (`Sod=137.53`, `Wbcc=8406.0`).
5. **NHANES 2013–2014 (`demographic` + `examination` + `labs` + `questionnaire`):**
   - Joined Cycle 8 (`SDDSRVYR=8`) on `SEQN` for adults `RIDAGEYR >= 20` ($N=5,581$).
   - Recoded survey missing codes `7, 9, 77, 99` to `NaN`.
   - Defined target `diabetes_risk_target = (LBXGH >= 6.5% OR DIQ010 == 1)`.
   - Excluded `medications.csv`, `LBXGH`, and `DIQ010` from `X` to guarantee zero target leakage.
