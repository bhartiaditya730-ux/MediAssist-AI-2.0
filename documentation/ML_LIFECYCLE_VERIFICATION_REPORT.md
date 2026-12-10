# ML Lifecycle Verification Report

**Project:** AI-Based Healthcare Assistance and Disease Prediction System (`D:\python_ml_project`)  
**Scope:** Independent verification of model development, serialized artifacts, dataset-specific integrity checks, pending datasets, and backend integration readiness.  
**Verification Script:** `scripts/verify_ml_lifecycle.py` (exited 0)  
**End-to-End Integration Check:** `test_new_lifecycle_e2e.py` (15/15 passed)

---

## 1. Model Development Verification

All six active tabular classification pipelines were trained independently on their respective datasets using Scikit-learn `Pipeline` + `ColumnTransformer` preprocessing fit strictly on training splits.

### 1.1 Heart Disease (Combined) — `heart_disease`
- **Dataset & Dimensions:** `heart_disease_combined.csv` — 920 raw rows $\rightarrow$ 918 unique rows (2 exact duplicates dropped); 13 input features (`age`, `sex`, `cp`, `trestbps`, `chol`, `fbs`, `restecg`, `thalach`, `exang`, `oldpeak`, `slope`, `ca`, `thal`), `source` dropped; Train = 734, Test = 184.
- **Target Variable:** Binary heart disease presence (`num` > 0).
- **Preprocessing Steps:** Masked `chol=0` (172 rows) and `trestbps=0` (1 row) to `NaN`; `ColumnTransformer` median/mode imputation + scaling/encoding inside `Pipeline(['preprocessor', 'classifier'])`.
- **Best Selected Model:** `SVM (RBF)` wrapped in `CalibratedClassifierCV`.

| Algorithm | CV F1 | CV Macro-F1 | CV ROC-AUC | Train Acc | Train F1 | Overfit Gap (Tr F1 - CV F1) | Test Acc | Precision | Recall | Specificity | Test F1 | Test ROC-AUC | Confusion Matrix `[[TN, FP], [FN, TP]]` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Baseline (Dummy) | 0.7123 | 0.3561 | 0.5000 | 0.5531 | 0.7123 | +0.0000 | 0.5543 | 0.5543 | 1.0000 | 0.0000 | 0.7133 | 0.5000 | `[[0, 82], [0, 102]]` |
| Logistic Regression | 0.8236 | 0.7993 | 0.8731 | 0.8147 | 0.8333 | +0.0097 | 0.8098 | 0.8190 | 0.8431 | 0.7683 | 0.8309 | 0.8844 | `[[63, 19], [16, 86]]` |
| Decision Tree | 0.7874 | 0.7467 | 0.7733 | 0.8556 | 0.8729 | +0.0855 | 0.7663 | 0.7706 | 0.8235 | 0.6951 | 0.7962 | 0.7962 | `[[57, 25], [18, 84]]` |
| Random Forest | 0.8314 | 0.8054 | 0.8691 | 0.9428 | 0.9493 | +0.1179 | 0.8098 | 0.8131 | 0.8529 | 0.7561 | 0.8325 | 0.9091 | `[[62, 20], [15, 87]]` |
| KNN (k=7) | 0.8301 | 0.8006 | 0.8585 | 0.8420 | 0.8606 | +0.0305 | 0.8152 | 0.8269 | 0.8431 | 0.7805 | 0.8350 | 0.8636 | `[[64, 18], [16, 86]]` |
| **SVM (RBF) (Best)** | **0.8373** | **0.8068** | **0.8733** | **0.8692** | **0.8852** | **+0.0479** | **0.7989** | **0.7876** | **0.8725** | **0.7073** | **0.8279** | **0.8894** | `[[58, 24], [13, 89]]` |
| Gradient Boosting | 0.8114 | 0.7838 | 0.8591 | 0.9101 | 0.9203 | +0.1089 | 0.8370 | 0.8273 | 0.8922 | 0.7683 | 0.8585 | 0.9127 | `[[63, 19], [11, 91]]` |

- **Overfitting/Underfitting Observations:** Selected `SVM (RBF)` shows a low train-vs-CV F1 gap (+0.0479) and highest CV F1 (0.8373). `Random Forest` (+0.1179) and `Gradient Boosting` (+0.1089) show moderate overfitting gaps.

---

### 1.2 Heart Disease (Cleveland) — `heart_disease_cleveland`
- **Dataset & Dimensions:** `heart_disease_cleveland.csv` — 303 rows $\times$ 14 columns (13 features + target); Train = 242, Test = 61.
- **Target Variable:** Binary heart disease presence.
- **Preprocessing Steps:** `ColumnTransformer` imputation + scaling/encoding inside `Pipeline(['preprocessor', 'classifier'])` (6 missing values handled within training pipeline).
- **Best Selected Model:** `SVM (RBF)` wrapped in `CalibratedClassifierCV`.

| Algorithm | CV F1 | CV Macro-F1 | CV ROC-AUC | Train Acc | Train F1 | Overfit Gap (Tr F1 - CV F1) | Test Acc | Precision | Recall | Specificity | Test F1 | Test ROC-AUC | Confusion Matrix `[[TN, FP], [FN, TP]]` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Baseline (Dummy) | 0.0000 | 0.3512 | 0.5000 | 0.5413 | 0.0000 | +0.0000 | 0.5410 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 0.5000 | `[[33, 0], [28, 0]]` |
| Logistic Regression | 0.8007 | 0.8231 | 0.8960 | 0.8512 | 0.8302 | +0.0295 | 0.8689 | 0.8125 | 0.9286 | 0.8182 | 0.8667 | 0.9513 | `[[27, 6], [2, 26]]` |
| Decision Tree | 0.7018 | 0.7348 | 0.7442 | 0.9256 | 0.9143 | +0.2125 | 0.7705 | 0.7059 | 0.8571 | 0.6970 | 0.7742 | 0.8030 | `[[23, 10], [4, 24]]` |
| Random Forest | 0.7841 | 0.8024 | 0.8796 | 0.9959 | 0.9955 | +0.2114 | 0.8852 | 0.8387 | 0.9286 | 0.8485 | 0.8814 | 0.9513 | `[[28, 5], [2, 26]]` |
| KNN (k=7) | 0.7847 | 0.8068 | 0.8793 | 0.8512 | 0.8302 | +0.0455 | 0.8361 | 0.7647 | 0.9286 | 0.7576 | 0.8387 | 0.9453 | `[[25, 8], [2, 26]]` |
| **SVM (RBF) (Best)** | **0.8102** | **0.8312** | **0.8883** | **0.8967** | **0.8848** | **+0.0746** | **0.8525** | **0.8065** | **0.8929** | **0.8182** | **0.8475** | **0.9448** | `[[27, 6], [3, 25]]` |
| Gradient Boosting | 0.7598 | 0.7788 | 0.8419 | 0.9917 | 0.9909 | +0.2311 | 0.8525 | 0.7879 | 0.9286 | 0.7879 | 0.8525 | 0.9459 | `[[26, 7], [2, 26]]` |

- **Overfitting/Underfitting Observations:** Tree ensembles (`Decision Tree` +0.2125, `Random Forest` +0.2114, `Gradient Boosting` +0.2311) exhibit substantial overfitting on this small 242-row training set. `SVM (RBF)` keeps the gap moderate (+0.0746) with the highest CV F1 (0.8102).

---

### 1.3 PIMA Indians Diabetes — `diabetes_pima`
- **Dataset & Dimensions:** `diabetes.csv` — 768 rows $\times$ 9 columns (8 features: `Pregnancies`, `Glucose`, `BloodPressure`, `SkinThickness`, `Insulin`, `BMI`, `DiabetesPedigreeFunction`, `Age`); Train = 614, Test = 154.
- **Target Variable:** `Outcome` (0 = Non-diabetic, 1 = Diabetic).
- **Preprocessing Steps:** Biological zero values (`Insulin`: 374, `SkinThickness`: 227, `BloodPressure`: 35, `BMI`: 11, `Glucose`: 5) masked as `NaN` and median-imputed inside `Pipeline(['preprocessor', 'classifier'])` fit strictly on training data.
- **Best Selected Model:** `Logistic Regression`.

| Algorithm | CV F1 | CV Macro-F1 | CV ROC-AUC | Train Acc | Train F1 | Overfit Gap (Tr F1 - CV F1) | Test Acc | Precision | Recall | Specificity | Test F1 | Test ROC-AUC | Confusion Matrix `[[TN, FP], [FN, TP]]` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Baseline (Dummy) | 0.0000 | 0.3945 | 0.5000 | 0.6515 | 0.0000 | +0.0000 | 0.6494 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 0.5000 | `[[100, 0], [54, 0]]` |
| **Logistic Regression (Best)** | **0.6545** | **0.7509** | **0.8434** | **0.7964** | **0.6702** | **+0.0157** | **0.7078** | **0.6000** | **0.5000** | **0.8200** | **0.5455** | **0.8130** | `[[82, 18], [27, 27]]` |
| Decision Tree | 0.5888 | 0.6958 | 0.7895 | 0.7948 | 0.7123 | +0.1235 | 0.7857 | 0.6981 | 0.6852 | 0.8400 | 0.6916 | 0.7887 | `[[84, 16], [17, 37]]` |
| Random Forest | 0.6341 | 0.7332 | 0.8344 | 0.8827 | 0.8182 | +0.1841 | 0.7403 | 0.6667 | 0.5185 | 0.8600 | 0.5833 | 0.8117 | `[[86, 14], [26, 28]]` |
| SVM (RBF) | 0.6262 | 0.7299 | 0.8340 | 0.8322 | 0.7325 | +0.1063 | 0.7208 | 0.6222 | 0.5185 | 0.8300 | 0.5657 | 0.7985 | `[[83, 17], [26, 28]]` |
| Gradient Boosting | 0.6216 | 0.7187 | 0.8222 | 0.8893 | 0.8274 | +0.2058 | 0.7403 | 0.6591 | 0.5370 | 0.8500 | 0.5918 | 0.8222 | `[[85, 15], [25, 29]]` |

- **Overfitting/Underfitting Observations:** `Logistic Regression` exhibits minimal overfitting (+0.0157 gap) and achieves the highest CV F1 (0.6545) and CV ROC-AUC (0.8434). Tree models (`Random Forest` +0.1841, `Gradient Boosting` +0.2058) overfit more strongly.

---

### 1.4 Indian Liver Patient Dataset (ILPD) — `liver_disease`
- **Dataset & Dimensions:** `Indian Liver Patient Dataset (ILPD).csv` — 583 raw rows $\rightarrow$ 570 unique rows (13 duplicates dropped), 10 features (`age`, `gender`, `tot_bilirubin`, `direct_bilirubin`, `alkphos`, `sgpt`, `sgot`, `tot_proteins`, `albumin`, `ag_ratio`); Train = 456, Test = 114.
- **Target Variable:** `is_patient` (remapped `1 -> 1` [liver patient], `2 -> 0` [non-patient]).
- **Preprocessing Steps:** Shifted header alignment corrected; `gender` encoded `Male -> 1`, `Female -> 0`; 4 `NaN` values in `ag_ratio` imputed inside `Pipeline(['preprocessor', 'classifier'])`.
- **Best Selected Model:** `Random Forest (Balanced)`.

| Algorithm | CV F1 | CV Macro-F1 | CV ROC-AUC | Train Acc | Train F1 | Overfit Gap (Tr F1 - CV F1) | Test Acc | Precision | Recall | Specificity | Test F1 | Test ROC-AUC | Confusion Matrix `[[TN, FP], [FN, TP]]` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Baseline (Dummy) | 0.8323 | 0.4161 | 0.5000 | 0.7127 | 0.8323 | +0.0000 | 0.7105 | 0.7105 | 1.0000 | 0.0000 | 0.8308 | 0.5000 | `[[0, 33], [0, 81]]` |
| Logistic Regression (Balanced) | 0.6849 | 0.6153 | 0.7182 | 0.6469 | 0.6945 | +0.0096 | 0.7281 | 0.9167 | 0.6790 | 0.8485 | 0.7801 | 0.8006 | `[[28, 5], [26, 55]]` |
| Decision Tree (Balanced) | 0.6345 | 0.5616 | 0.6361 | 0.7127 | 0.7570 | +0.1225 | 0.7456 | 0.8824 | 0.7407 | 0.7576 | 0.8054 | 0.7735 | `[[25, 8], [21, 60]]` |
| **Random Forest (Balanced) (Best)** | **0.7390** | **0.6287** | **0.7139** | **0.8487** | **0.8812** | **+0.1422** | **0.7018** | **0.8615** | **0.6914** | **0.7273** | **0.7671** | **0.7890** | `[[24, 9], [25, 56]]` |
| SVM (Balanced) | 0.8318 | 0.4657 | 0.7048 | 0.7259 | 0.8379 | +0.0061 | 0.7193 | 0.7168 | 1.0000 | 0.0303 | 0.8351 | 0.8028 | `[[1, 32], [0, 81]]` |
| Gradient Boosting | 0.8017 | 0.5691 | 0.6873 | 0.8838 | 0.9233 | +0.1216 | 0.7018 | 0.7238 | 0.9383 | 0.1212 | 0.8172 | 0.7486 | `[[4, 29], [5, 76]]` |

- **Overfitting/Underfitting Observations:** `Random Forest (Balanced)` has a moderate overfitting gap (+0.1422), whereas `SVM (Balanced)` and `Gradient Boosting` collapse toward predicting the positive majority class (Specificity 0.0303 and 0.1212). Note the trade-off with `Logistic Regression (Balanced)`, which achieved a much smaller gap (+0.0096) and higher test Specificity (0.8485) and ROC-AUC (0.8006).

---

### 1.5 Chronic Kidney Disease — `kidney_disease`
- **Dataset & Dimensions:** `new_model.csv` — 400 rows $\times$ 14 columns (13 features: `Bp`, `Sg`, `Al`, `Su`, `Rbc`, `Bu`, `Sc`, `Sod`, `Pot`, `Hemo`, `Wbcc`, `Rbcc`, `Htn`); Train = 320, Test = 80.
- **Target Variable:** `Class` (CKD vs Not CKD).
- **Preprocessing Steps:** `Htn` float artifact (`0.37`) rounded to `0`; `ColumnTransformer` preprocessing inside `Pipeline(['preprocessor', 'classifier'])`.
- **Best Selected Model:** `SVM (RBF)` wrapped in `CalibratedClassifierCV`.

| Algorithm | CV F1 | CV Macro-F1 | CV ROC-AUC | Train Acc | Train F1 | Overfit Gap (Tr F1 - CV F1) | Test Acc | Precision | Recall | Specificity | Test F1 | Test ROC-AUC | Confusion Matrix `[[TN, FP], [FN, TP]]` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Baseline (Dummy) | 0.7692 | 0.3846 | 0.5000 | 0.6250 | 0.7692 | +0.0000 | 0.6250 | 0.6250 | 1.0000 | 0.0000 | 0.7692 | 0.5000 | `[[0, 30], [0, 50]]` |
| Logistic Regression | 0.9821 | 0.9770 | 0.9992 | 0.9906 | 0.9925 | +0.0104 | 0.9750 | 1.0000 | 0.9600 | 1.0000 | 0.9796 | 0.9973 | `[[30, 0], [2, 48]]` |
| Decision Tree | 0.9699 | 0.9600 | 0.9665 | 0.9938 | 0.9950 | +0.0251 | 0.9625 | 0.9796 | 0.9600 | 0.9667 | 0.9697 | 0.9730 | `[[29, 1], [2, 48]]` |
| Random Forest | 0.9877 | 0.9832 | 0.9994 | 1.0000 | 1.0000 | +0.0123 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | `[[30, 0], [0, 50]]` |
| KNN (k=5) | 0.9773 | 0.9702 | 0.9942 | 0.9844 | 0.9874 | +0.0101 | 0.9750 | 1.0000 | 0.9600 | 1.0000 | 0.9796 | 0.9843 | `[[30, 0], [2, 48]]` |
| **SVM (RBF) (Best)** | **0.9873** | **0.9834** | **1.0000** | **0.9938** | **0.9950** | **+0.0077** | **0.9750** | **1.0000** | **0.9600** | **1.0000** | **0.9796** | **0.9973** | `[[30, 0], [2, 48]]` |
| Gradient Boosting | 0.9853 | 0.9797 | 0.9985 | 1.0000 | 1.0000 | +0.0147 | 0.9875 | 1.0000 | 0.9800 | 1.0000 | 0.9899 | 1.0000 | `[[30, 0], [1, 49]]` |

- **Overfitting/Underfitting Observations:** Train-vs-CV gaps are tiny across all models (`SVM (RBF)` = +0.0077). However, see Section 3.4 regarding pre-split global mean imputation in the source CSV.

---

### 1.6 NHANES Cardiometabolic Risk — `nhanes_cardiometabolic`
- **Dataset & Dimensions:** NHANES 2013–2014 (Cycle 8, `SDDSRVYR=8`) adults $\ge 20$ years joined on `SEQN` (`data/features/nhanes_2013_2014_adults.csv`) — 5,581 rows, 8 features (`RIDAGEYR`, `gender`, `BMXBMI`, `BMXWAIST`, `BPXSY1`, `BPXDI1`, `LBXTC`, `LBDHDD`); Train = 4,464, Test = 1,117.
- **Target Variable:** Cardiometabolic risk indicator (derived from questionnaire/labs without target or medication leakage in input features).
- **Preprocessing Steps:** `ColumnTransformer` imputation + scaling/encoding inside `Pipeline(['preprocessor', 'classifier'])`.
- **Best Selected Model:** `Random Forest (Balanced)`.

| Algorithm | CV F1 | CV Macro-F1 | CV ROC-AUC | Train Acc | Train F1 | Overfit Gap (Tr F1 - CV F1) | Test Acc | Precision | Recall | Specificity | Test F1 | Test ROC-AUC | Confusion Matrix `[[TN, FP], [FN, TP]]` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Baseline (Dummy) | 0.0000 | 0.4584 | 0.5000 | 0.8466 | 0.0000 | +0.0000 | 0.8469 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 0.5000 | `[[946, 0], [171, 0]]` |
| Logistic Regression (Balanced) | 0.4389 | 0.6230 | 0.8022 | 0.7151 | 0.4455 | +0.0066 | 0.7001 | 0.3038 | 0.7427 | 0.6924 | 0.4312 | 0.7943 | `[[655, 291], [44, 127]]` |
| Decision Tree (Balanced) | 0.4060 | 0.5812 | 0.7718 | 0.6915 | 0.4577 | +0.0517 | 0.6643 | 0.2821 | 0.7719 | 0.6448 | 0.4131 | 0.7606 | `[[610, 336], [39, 132]]` |
| **Random Forest (Balanced) (Best)** | **0.4371** | **0.6289** | **0.8068** | **0.7948** | **0.5896** | **+0.1525** | **0.7144** | **0.3150** | **0.7368** | **0.7104** | **0.4413** | **0.8005** | `[[672, 274], [45, 126]]` |
| Gradient Boosting | 0.2921 | 0.6049 | 0.8071 | 0.8835 | 0.4526 | +0.1605 | 0.8406 | 0.4545 | 0.2047 | 0.9556 | 0.2823 | 0.7988 | `[[904, 42], [136, 35]]` |

- **Overfitting/Underfitting Observations:** `Random Forest (Balanced)` achieves the best CV Macro-F1 (0.6289) and Test Recall (0.7368) with a moderate overfitting gap (+0.1525). Unbalanced `Gradient Boosting` collapses on minority recall (0.2047) despite high accuracy (0.8406).

---

## 2. Model Artifacts Verification

All 6 active model directories under `models/` and `models/model_registry.json` were verified by `scripts/verify_ml_lifecycle.py`:

| Model Key | Artifact Path | Pipeline Steps | Final Classifier Estimator | `feature_names_in_ == meta['feature_order']` | Metadata Present |
|---|---|---|---|---|---|
| `heart_disease` | `models/heart_disease/model.joblib` | `['preprocessor', 'classifier']` | `CalibratedClassifierCV` | `True` (13 features) | `True` |
| `heart_disease_cleveland` | `models/heart_disease_cleveland/model.joblib` | `['preprocessor', 'classifier']` | `CalibratedClassifierCV` | `True` (13 features) | `True` |
| `diabetes_pima` | `models/diabetes_pima/model.joblib` | `['preprocessor', 'classifier']` | `LogisticRegression` | `True` (8 features) | `True` |
| `liver_disease` | `models/liver_disease/model.joblib` | `['preprocessor', 'classifier']` | `RandomForestClassifier` | `True` (10 features) | `True` |
| `kidney_disease` | `models/kidney_disease/model.joblib` | `['preprocessor', 'classifier']` | `CalibratedClassifierCV` | `True` (13 features) | `True` |
| `nhanes_cardiometabolic` | `models/nhanes_cardiometabolic/model.joblib` | `['preprocessor', 'classifier']` | `RandomForestClassifier` | `True` (8 features) | `True` |

- **Obsolete Model Check:** Searching `backend/` for obsolete `ml_models` references returned `[]` (none). No obsolete models are silently loaded.

---

## 3. Dataset-Specific Integrity Checks

1. **Heart Disease (Cleveland vs. Combined Overlap):** Confirmed `cleveland_exact_match=true` with `cleveland_unique_row_overlap=303` inside `heart_disease_combined.csv` (920 raw rows $\rightarrow$ 918 unique rows after dropping 2 duplicates). `chol=0` (123/123 in Switzerland, 49/200 in VA) and `trestbps=0` (1 row) were masked to `NaN` prior to pipeline imputation.
2. **Diabetes (PIMA):** Confirmed leakage-free preprocessing: biological zeros (`Insulin` 374, `SkinThickness` 227, `BloodPressure` 35, `BMI` 11, `Glucose` 5) are converted to `NaN` and imputed inside `ColumnTransformer` fit exclusively on the 614-row training fold.
3. **Liver Disease (ILPD):** Confirmed shifted header alignment was corrected, 13 duplicate rows were removed (583 $\rightarrow$ 570), `gender` was mapped `Male -> 1 / Female -> 0`, and target `is_patient` was mapped `1 -> 1 / 2 -> 0`.
4. **Kidney Disease (`new_model.csv`):** Confirmed `Htn=0.37` (2 rows) was rounded to `0` and all 13 feature columns align. **Important Caveat:** The source `new_model.csv` dataset was pre-imputed with global column means before publication (e.g., `Sod=137.53` appears 87 times, `Wbcc=8406.0` appears 106 times), meaning its 97.5%–100% test metrics carry an inherent pre-split data leakage caveat from the upstream dataset.
5. **NHANES (2013–2014):** Confirmed `SDDSRVYR=8` consistency across all 6 joined components (`9,813` common `SEQN` identifiers, filtered to `5,581` adults $\ge 20$ years). `medications.csv` (`latin1`, 20,194 rows / 10,175 unique `SEQN`) was excluded from predictive inputs to prevent target/treatment leakage.

---

## 4. Pending Datasets

- `obesity_classification` (`ObesityDataSet_raw_and_data_sinthetic.csv`) — **PENDING** (dataset absent from `data/incoming/` and `Datasets_1.zip`).
- `blood_cell_cancer` (`bloodcells_dataset/`) — **PENDING** (image dataset absent from `data/incoming/` and `Datasets_1.zip`).

---

## 5. Integration Readiness Verdict

**READY (for all 6 active tabular models).**  
All 6 models load cleanly from `models/*/model.joblib`, bundle their Scikit-learn preprocessing pipelines, match `feature_names_in_` to `metadata.json` `feature_order`, have zero obsolete `ml_models/` references in `backend/`, and passed `test_new_lifecycle_e2e.py` (15/15). `obesity_classification` and `blood_cell_cancer` remain **PENDING** until their datasets are provided.
