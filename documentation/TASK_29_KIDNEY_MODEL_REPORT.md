# Task 29 – Phase 3: Experimental UCI Kidney Disease Model Report

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Script:** `scripts/training/train_kidney.py`  
**Artifacts:** `models/experimental/kidney/` (`model.joblib`, `logistic_regression.joblib`, `random_forest.joblib`, `metadata.json`, `classification_report.txt`)  
**Status:** **PASS** (Experimental candidate trained & evaluated; production `models/kidney_disease/model.joblib` untouched)

---

## 1. Dataset, Schema & Leakage-Free Preprocessing
- **Source:** `data/raw/new_model.csv` (`400` rows × `14` columns; `0` nulls, `0` duplicates).
- **Preserved 13-Feature Schema:** `Bp`, `Sg`, `Al`, `Su`, `Rbc`, `Bu`, `Sc`, `Sod`, `Pot`, `Hemo`, `Wbcc`, `Rbcc`, `Htn`.
- **Class Distribution (`Class`):** `1` (CKD): `250` (`62.5%`), `0` (Not CKD): `150` (`37.5%`).
- **Split:** Stratified `80/20` (`random_state=42`) -> `320` train / `80` test + 5-fold `StratifiedKFold` CV.
- **ColumnTransformer Pipeline:**
  - Continuous numerical (`Bp`, `Sg`, `Bu`, `Sc`, `Sod`, `Pot`, `Hemo`, `Wbcc`, `Rbcc`): `SimpleImputer(strategy='median')` + `StandardScaler()`.
  - Discrete/categorical-ordinal (`Al`, `Su`, `Rbc`, `Htn`): `SimpleImputer(strategy='most_frequent')`.

---

## 2. Evaluation & Comparison vs Production

| Model | CV Acc (5-fold) | CV F1-Macro | Test Acc | Test Macro Prec | Test Macro Rec | Test Macro F1 | Test ROC-AUC | Overfit Gap | Confusion Matrix |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Exp. LogisticRegression** | `0.9719` | `0.9704` | `0.9750` | `0.9688` | `0.9800` | `0.9737` | `0.9980` | `0.0125` | `[[30, 0], [2, 48]]` |
| **Exp. RandomForest** | `0.9875` | `0.9866` | **`1.0000`** | **`1.0000`** | **`1.0000`** | **`1.0000`** | **`1.0000`** | `0.0000` | `[[30, 0], [0, 50]]` |
| **Prod. `kidney_disease` (SVM RBF)** | — | — | `0.9750` | — | — | — | `0.9973` | — | `[[30, 0], [2, 48]]` |

---

## 3. Overfitting, Class Imbalance & Caveat
- `class_weight='balanced'` handled the `62.5% / 37.5%` class split without minority-class collapse.
- `new_model.csv` is a pre-imputed 400-row UCI CKD derivative (`n=80` test rows), so `1.0000` test accuracy should be treated with caution and validated on external un-imputed cohorts before any production promotion.
- **Recommendation:** Keep production `kidney_disease` (`SVM RBF`) intact; retain `models/experimental/kidney/` as an experimental candidate.
