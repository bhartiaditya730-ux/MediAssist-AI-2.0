# Task 29 – Phase 1: Existing Project & Notebook Dataset Audit Report

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Date:** 2026-12-08  
**Runtime Environment:** Python `3.12.0` (`.\venv\Scripts\python.exe`), `torch==2.15.0+cpu` (`CUDA available=False`), `scikit-learn==1.9.1`, `tensorflow=NOT_INSTALLED`.

---

## 1. Executive Data Availability Summary

| # | Notebook | Expected Dataset | Local Availability | Status |
|---:|---|---|---|---|
| 1 | `pima-indians-diabetes.ipynb` | `diabetes.csv` | **AVAILABLE:** `data/raw/diabetes.csv` (and `data/diabetes.csv`, `data/processed/pima_diabetes_clean.csv`) | **READY (Experimental Comparison)** |
| 2 | `uci_kidney.ipynb` | `new_model.csv` | **AVAILABLE:** `data/raw/new_model.csv` (and `data/processed/kidney_ckd_clean.csv`) | **READY (Experimental Comparison)** |
| 3 | `blood-cell-cancer-detection.ipynb` | `bloodcells_dataset` (8 folders) | **AVAILABLE:** `data/user_ml_projects/datasets/blood_cell_images/` (`17,092` images across 8 classes; `train`/`val`/`test` manifests exist) | **READY (Experimental 6-Class vs Existing 8-Class PyTorch)** |
| 4 | `obesity-level-classification-with-99-accuracy.ipynb` | `ObesityDataSet_raw_and_data_sinthetic.csv` | **MISSING:** Only `.ipynb` files exist in `data/`; CSV is absent on disk | **BLOCKED / NOT TESTED** |

---

## 2. Detailed Notebook & Dataset Audit

### Notebook 1: `pima-indians-diabetes.ipynb`
- **Local Dataset:** `data/raw/diabetes.csv` — `768` rows × `9` columns (`0` nulls, `0` duplicates).
- **Features (8 numeric):** `Pregnancies`, `Glucose`, `BloodPressure`, `SkinThickness`, `Insulin`, `BMI`, `DiabetesPedigreeFunction`, `Age`.
- **Target:** `Outcome` (`0`: `500` [65.1%], `1`: `268` [34.9%]).
- **Notebook Leakage & Issues Identified:**
  1. Notebook calls `filling_zeroes(df.copy(), df.columns[1:8])` using `df.groupby('Outcome')[col].transform('median')` across the **entire dataset before `train_test_split`**, causing **target + split leakage** (note: `df.columns[1:8]` also includes `Age` and `DiabetesPedigreeFunction` where zeros don't occur or shouldn't be target-imputed; `Pregnancies=0` is valid and excluded).
  2. Notebook trains `lr.fit(x_train, y_train)` unscaled (`#19`) before `make_pipeline(StandardScaler(), LogisticRegression(...))` (`#21`), and compares Logistic Regression vs un-tuned `RandomForestClassifier()`.
- **Existing Production Model (`models/diabetes_pima/model.joblib`):** Already uses a leakage-free `Pipeline` (`LogisticRegression v2.0.0`, test ROC-AUC `0.8130`), so any new Task 29 training must be stored in `models/experimental/diabetes/` and NOT overwrite production without controlled comparison & approval.

### Notebook 2: `uci_kidney.ipynb`
- **Local Dataset:** `data/raw/new_model.csv` — `400` rows × `14` columns (`0` NaNs, `0` duplicates).
- **Features (13):** `Bp`, `Sg`, `Al`, `Su`, `Rbc`, `Bu`, `Sc`, `Sod`, `Pot`, `Hemo`, `Wbcc`, `Rbcc`, `Htn` *(note: `new_model.csv` is already numerically encoded from UCI CKD, though `Rbc`, `Htn`, `Al`, `Su` represent discrete/categorical-ordinal clinical attributes)*.
- **Target:** `Class` (`1` = CKD: `250` [62.5%], `0` = Not CKD: `150` [37.5%]).
- **Notebook Approach:** Stratified `80/20` split (`random_state=42`), compares `RandomForestClassifier(n_estimators=100, class_weight='balanced')` and `LogisticRegression(max_iter=1000, class_weight='balanced')` inside `Pipeline` with `SimpleImputer(strategy='median')` + `StandardScaler`.
- **Existing Production Model (`models/kidney_disease/model.joblib`):** Active SVM (RBF) pipeline using the exact same `13` features (`Test Acc=0.9750`, `ROC-AUC=0.9973`). New RF vs LR comparison will be saved under `models/experimental/kidney/`.

### Notebook 3: `blood-cell-cancer-detection.ipynb`
- **Local Dataset:** `data/user_ml_projects/datasets/blood_cell_images/` (`17,092` total images across **8** folders):
  - `basophil` (`1,218`), `eosinophil` (`3,117`), `erythroblast` (`1,551`), `ig` (`2,895`), `lymphocyte` (`1,214`), `monocyte` (`1,420`), `neutrophil` (`3,329`), `platelet` (`2,348`).
- **Notebook Approach & Compatibility Findings:**
  1. Uses **TensorFlow/Keras** (`ImageDataGenerator`, `224×224` RGB, `batch_size=16`, `Bloods.h5`). However, **TensorFlow is NOT installed** in `.\venv\Scripts\python.exe`, and the existing production/Task 19 stack uses **PyTorch (`2.15.0+cpu`, CUDA unavailable)** with `MLP`, `CustomCNN`, `ResNet18`, `EfficientNet-B0`, and `Grad-CAM`.
  2. Notebook explicitly **excludes `'ig'` and `'neutrophil'`** (reducing `8` classes to `6` classes: `basophil`, `eosinophil`, `erythroblast`, `lymphocyte`, `monocyte`, `platelet`).
  3. **Compatibility Rule:** The existing 8-class PyTorch pipeline (`test_advanced_blood_cell_e2e.py`) is active and verified. Therefore, any 6-class experiment derived from the notebook MUST be trained in **PyTorch** (avoiding TensorFlow conflicts on CPU-only Windows) and stored separately in `models/experimental/blood_cell/` without replacing the 8-class production/Task 19 models.

### Notebook 4: `obesity-level-classification-with-99-accuracy.ipynb`
- **Expected Dataset:** `ObesityDataSet_raw_and_data_sinthetic.csv` (`2,111` rows, `17` attributes, `7` `NObeyesdad` classes).
- **Local Availability:** **MISSING** — searched entire `data/` tree; only `.ipynb` files are present.
- **Notebook Leakage & Issues Identified:**
  1. Notebook evaluates models using `x_norm = scaler.transform(x)` on the **entire dataset (`x`, `y`)** (`#128`, `#138`, `#147`, `#152`) rather than held-out `x_test`, invalidating the claimed `99%` test accuracy.
  2. **Expected Source for Acquisition:** UCI Machine Learning Repository — *Estimation of Obesity Levels Based On Eating Habits and Physical Condition* (ID `544`, `ObesityDataSet_raw_and_data_sinthetic.csv`).
- **Status:** **BLOCKED / NOT TESTED** until `ObesityDataSet_raw_and_data_sinthetic.csv` is placed in `data/raw/` (per rule: do not fabricate records or claim 99% accuracy).

---

## 3. Recommended Next Step (Awaiting User Approval)
1. Proceed with **Phases 2, 3, 4, 6–11** for the 3 available datasets (`diabetes.csv`, `new_model.csv`, `blood_cell_images` 6-class experimental PyTorch model in `models/experimental/`) while keeping all 6 production models and the 8-class blood-cell suite untouched.
2. Provide `data/raw/ObesityDataSet_raw_and_data_sinthetic.csv` if you want Phase 5 (`obesity_classification`) trained and enabled; otherwise it remains honestly marked `BLOCKED / NOT TESTED`.
