# Task 29 – Phase 2: Experimental PIMA Diabetes Model Report

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Script:** `scripts/training/train_diabetes.py`  
**Artifacts:** `models/experimental/diabetes/` (`model.joblib`, `logistic_regression.joblib`, `random_forest.joblib`, `metadata.json`, `classification_report.txt`)  
**Status:** **PASS** (Experimental candidate trained & evaluated; production `models/diabetes_pima/model.joblib` untouched)

---

## 1. Dataset & Leakage-Free Preprocessing
- **Source:** `data/raw/diabetes.csv` (`768` rows × `9` columns; `0` nulls, `0` duplicates).
- **Class Distribution (`Outcome`):** `0` (No Diabetes): `500` (`65.1%`), `1` (Diabetes): `268` (`34.9%`).
- **Split:** Stratified `80/20` (`random_state=42`) -> `614` train / `154` test.
- **Leakage-Free Pipeline:** `ZeroToNaNTransformer` (masks biologically impossible zeros on `Glucose`, `BloodPressure`, `SkinThickness`, `Insulin`, `BMI` while preserving valid zeros in `Pregnancies`) -> `SimpleImputer(strategy='median')` -> `StandardScaler()` -> Classifier (fit strictly inside CV folds and `X_train`).

---

## 2. Evaluation & Comparison vs Production

| Model | CV Acc (5-fold) | CV F1-Macro | Test Acc | Test Macro Prec | Test Macro Rec | Test Macro F1 | Test ROC-AUC | Overfit Gap (Train-Test Acc) | Confusion Matrix |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Exp. LogisticRegression** | `0.7882` | `0.7509` | `0.7078` | `0.6761` | `0.6600` | `0.6651` | `0.8130` | `0.0886` | `[[82, 18], [27, 27]]` |
| **Exp. RandomForest (`class_weight='balanced'`)** | `0.7655` | `0.7527` | **`0.7208`** | **`0.7075`** | **`0.7254`** | **`0.7090`** | **`0.8178`** | `0.1506` | `[[71, 29], [14, 40]]` |
| **Prod. `diabetes_pima` (Logistic Regression v2.0.0)** | — | — | — | — | — | — | `0.8130` | — | — |

---

## 3. Overfitting, Class Imbalance & Recommendation
- **Class Imbalance:** `class_weight='balanced'` in Random Forest improved positive-class recall (`40/54 = 74.1%` vs `27/54 = 50.0%` in Logistic Regression) and raised Test Macro F1 from `0.6651` to `0.7090`.
- **Overfitting Assessment:** Random Forest shows a larger train-test accuracy gap (`0.1506` vs `0.0886` for Logistic Regression), so Logistic Regression remains better calibrated/regularized while Random Forest offers higher sensitivity.
- **Recommendation:** Keep production `diabetes_pima` (`Logistic Regression v2.0.0`) intact; retain `models/experimental/diabetes/` as an experimental candidate for further threshold/calibration validation.
