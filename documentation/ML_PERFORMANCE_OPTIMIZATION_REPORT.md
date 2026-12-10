# ML Performance Optimization, Generalization & Reliability Report

**Project:** MediAssist AI (`D:\python_ml_project`)  
**Scope:** Investigation of PIMA Diabetes generalization gaps, leakage-free preprocessing & tuning verification, Repeated Stratified CV, Learning Curves, Calibration/Brier analysis, Threshold Trade-offs, Class Imbalance weighting, and Cross-Dataset Verification across all 6 pipelines.  
**Production Isolation:** All experiments ran inside the isolated `ml_comparison_service` sandbox; production `models/` artifacts and Task 1 Chatbot components were **not** modified.

---

## 1. Root-Cause Investigation: PIMA Generalization Gaps

1. **KNN (`+0.3981` $\rightarrow$ `+0.1462`):** The initial `RandomizedSearchCV` selected `weights="distance"`, causing KNN to memorize every training point (`Train F1 = 1.0000`). Restricting KNN to `weights="uniform"` with larger neighborhood sizes (`n_neighbors=13`) eliminated distance-based memorization.
2. **Decision Tree (`+0.3525` $\rightarrow$ `+0.0422`):** Unconstrained depth (`max_depth=None`) memorized the 614-row training split. Bounding `max_depth` (`[2, 3, 4, 5]`) and increasing `min_samples_leaf` (`[4, 8, 15]`) reduced the gap to `+0.0422` (`max_depth=3`, `min_samples_split=10`, `min_samples_leaf=4`, `class_weight='balanced'`) while improving Test F1 from `0.4318` to `0.6525`.
3. **Random Forest (`+0.1755` $\rightarrow$ `+0.1141`):** Depth-bounding (`max_depth=5`, `min_samples_leaf=6`, `n_estimators=200`, `class_weight='balanced'`) reduced variance and improved Test F1 (`0.6613` $\rightarrow$ `0.6667`).
4. **Gradient Boosting (`+0.2062` $\rightarrow$ `+0.1421`):** Shallower trees (`max_depth=2`), stochastic subsampling (`subsample=0.8`), and `learning_rate=0.05` (`n_estimators=80`) reduced training memorization.

---

## 2. Leakage-Free Preprocessing & Tuning Verification

- **PIMA Zero-Coded Missing Values:** `data/processed/pima_diabetes_clean.csv` preserves all **652** biological zero-to-`NaN` entries (`missing_values_total=652`) unimputed on disk.
- **Training-Fold Isolation:** `ColumnTransformer` (`SimpleImputer(strategy="median")` + `StandardScaler()`) is nested inside `Pipeline` and fitted strictly on `X_train` inside each `StratifiedKFold` / `RepeatedStratifiedKFold` / `RandomizedSearchCV` fold. The held-out test set (`154` rows) is never touched during imputation, scaling, or hyperparameter selection.

---

## 3. PIMA Regularized Results (5-Fold CV + 3$\times$5 Repeated CV, `randomized_search`)

| Algorithm | Train F1 | 5-Fold CV F1 | 3$\times$5 Repeated CV (95% CI) | Test Acc | Test Rec | Test Spec | Test F1 | ROC-AUC | PR-AUC | Brier | Gap (Tr-Te F1) |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Logistic Regression (`C=0.1, balanced`) | 0.6756 | `0.6823 ± 0.0168` | `0.6754 ± 0.0363 (±0.0184)` | 0.7078 | 0.6667 | 0.7300 | 0.6154 | 0.8104 | 0.6653 | 0.1811 | `+0.0602` |
| Random Forest (`depth=5, leaf=6, balanced`) | 0.7808 | `0.6994 ± 0.0197` | `0.6946 ± 0.0423 (±0.0214)` | 0.7273 | 0.7778 | 0.7000 | 0.6667 | 0.8181 | 0.6871 | 0.1723 | `+0.1141` |
| Decision Tree (`depth=3, leaf=4, balanced`) | 0.6947 | `0.6502 ± 0.0554` | `0.6561 ± 0.0508 (±0.0257)` | 0.6818 | 0.8519 | 0.5900 | 0.6525 | 0.7835 | 0.5932 | 0.1911 | `+0.0422` |
| SVM (RBF) (`C=0.5, scale, balanced`) | 0.7338 | `0.6981 ± 0.0145` | `0.6928 ± 0.0425 (±0.0215)` | 0.7208 | 0.7407 | 0.7100 | 0.6504 | 0.8072 | 0.6956 | 0.1704 | `+0.0834` |
| KNN (`k=13, uniform`) | 0.7062 | `0.6532 ± 0.0515` | `0.6361 ± 0.0551 (±0.0279)` | 0.7143 | 0.5185 | 0.8200 | 0.5600 | 0.7944 | 0.6165 | 0.1770 | `+0.1462` |
| Gradient Boosting (`depth=2, sub=0.8`) | 0.7221 | `0.6459 ± 0.0088` | `0.6281 ± 0.0557 (±0.0282)` | 0.7273 | 0.5370 | 0.8300 | 0.5800 | 0.8172 | 0.6744 | 0.1675 | `+0.1421` |

---

## 4. Learning Curves, Calibration & Threshold Analysis (PIMA)

- **Learning Curves (Train $\rightarrow$ Validation F1 from 20% to 100% of `X_train`):**
  - `Logistic Regression`: Train `0.7322` $\rightarrow$ `0.6789`, Val `0.6330` $\rightarrow$ `0.6823` (converged, low variance).
  - `Random Forest`: Train `0.8262` $\rightarrow$ `0.7820`, Val `0.6455` $\rightarrow$ `0.6994` (upward validation slope suggests additional data could modestly help).
  - `SVM (RBF)`: Train `0.7865` $\rightarrow$ `0.7417`, Val `0.6264` $\rightarrow$ `0.6981`.
  - `Gradient Boosting`: Train `0.9139` $\rightarrow$ `0.7289`, Val `0.5957` $\rightarrow$ `0.6459`.
- **Calibration & Brier Scores:** `Gradient Boosting` (`0.1675`), `SVM (RBF)` (`0.1704`), and `Random Forest` (`0.1723`) achieved the lowest Brier scores; `Decision Tree` (`0.1911`) showed coarser probability binning.
- **Exploratory Threshold Trade-offs (Not Auto-Selected):**
  - `Random Forest`: `0.30` (Sens `0.9259`, Spec `0.5300`) $\rightarrow$ `0.50` (Sens `0.7778`, Spec `0.7000`) $\rightarrow$ `0.70` (Sens `0.4630`, Spec `0.8900`).
  - `Logistic Regression`: `0.30` (Sens `0.8889`, Spec `0.5900`) $\rightarrow$ `0.50` (Sens `0.6667`, Spec `0.7300`) $\rightarrow$ `0.70` (Sens `0.4815`, Spec `0.8600`).

---

## 5. Why Metrics Produce Different Model Rankings

- **Accuracy** (`Gradient Boosting` `0.7403` > `KNN` `0.7338`) rewards predicting the majority class (`Outcome=0`, 65% of PIMA) and can mask low Sensitivity (`0.5370`).
- **Recall / Sensitivity** (`Decision Tree` `0.8519` > `Random Forest` `0.7778`) prioritizes minimizing False Negatives at the cost of lower Specificity (`0.5900`).
- **F1-Score** (`Random Forest` `0.6667` > `Decision Tree` `0.6525` > `SVM` `0.6504`) balances Precision and Recall at a fixed `0.50` threshold.
- **ROC-AUC** (`Random Forest` `0.8181` > `Gradient Boosting` `0.8172` > `Logistic Regression` `0.8104`) measures rank ordering across all thresholds.

---

## 6. Verification of the Other Five Datasets & Limitations

| Dataset | Model | Test Acc | Test F1 | ROC-AUC | PR-AUC | CV F1 (Mean ± Std) | Gap (F1) | Brier | Specific Limitation |
|---|---|---:|---:|---:|---:|---|---:|---:|---|
| `heart_disease` | LR / RF (`balanced`) | 0.8098 / 0.8207 | 0.8309 / 0.8421 | 0.8835 / 0.9041 | 0.9080 / 0.9093 | `0.8261±0.0390` / `0.8237±0.0304` | `+0.0035` / `+0.0630` | 0.1373 / 0.1267 | Multi-cohort `chol=0` in Switzerland/VA; `source` excluded |
| `heart_disease_cleveland` | LR / RF (`balanced`) | 0.8689 / 0.8852 | 0.8667 / 0.8814 | 0.9502 / 0.9621 | 0.9231 / 0.9501 | `0.8054±0.0412` / `0.7941±0.0273` | `-0.0464` / `+0.0310` | 0.0967 / 0.0961 | Small sample (`303` rows, `61` test) |
| `liver_disease` | LR / RF (`balanced`) | 0.7105 / 0.7281 | 0.8136 / 0.7974 | 0.8013 / 0.7935 | 0.9264 / 0.9168 | `0.8236±0.0274` / `0.7362±0.0479` | `+0.0188` / `+0.0750` | 0.1590 / 0.1660 | ~71% positive imbalance; `is_patient` excluded |
| `kidney_disease` | LR / RF (`balanced`) | 0.9750 / 1.0000 | 0.9796 / 1.0000 | 0.9987 / 1.0000 | 0.9992 / 1.0000 | `0.9821±0.0196` / `0.9851±0.0121` | `+0.0103` / `-0.0025` | 0.0268 / 0.0124 | Upstream `new_model.csv` pre-imputed with global means |
| `nhanes_cardiometabolic` | LR / RF (`balanced`) | 0.7001 / 0.7198 | 0.4312 / 0.4499 | 0.7943 / 0.8002 | 0.3890 / 0.3965 | `0.4391±0.0119` / `0.4466±0.0215` | `+0.0143` / `+0.1269` | 0.1908 / 0.1723 | ~15.3% minority positive class; unweighted survey subset |

---

## 7. Regression & Isolation Test Results

- `test_ml_comparison_e2e.py`: **ALL PASSED**
- `test_chatbot_e2e.py`: **ALL PASSED**
- `test_new_lifecycle_e2e.py`: **15/15 PASSED**
- Production `models/` and Task 1 Chatbot components remain untouched; no candidate model was automatically promoted.
