# Model Training, Comparison & Evaluation Report

**Pipeline Script:** `scripts/run_ml_lifecycle.py`  
**Model Selection Criterion:** 5-Fold Stratified CV Macro-F1 (tie-break by CV ROC-AUC) on 80% training data.  
**Evaluation Charts:** Saved in `reports/figures/*_confusion_matrix.png`, `*_roc_pr.png`, `*_model_comparison.png`.  

---

## Model Comparison & Final Test Results (20% Untouched Test Split)

| Task | Dataset (Train / Test) | Best Selected Model | CV F1 (Mean) | Test Accuracy | Sensitivity (Recall) | Specificity | Test F1 | Test ROC-AUC |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Heart Disease (Combined)** | `heart_disease_combined.csv` (734 / 184) | **SVM (RBF)** | 0.8373 | 79.89% | 87.25% | 70.73% | 0.8271 | 0.8894 |
| **Heart Disease (Cleveland)** | `heart_disease_cleveland.csv` (242 / 61) | **SVM (RBF)** | 0.8102 | 85.25% | 89.29% | 81.82% | 0.8475 | 0.9448 |
| **PIMA Diabetes** | `diabetes.csv` (614 / 154) | **Logistic Regression** | 0.6545 | 70.78% | 50.00% | 82.00% | 0.5455 | 0.8130 |
| **Liver Disease (ILPD)** | `ILPD.csv` (456 / 114) | **Random Forest (Balanced)** | 0.7390 | 70.18% | 69.14% | 72.73% | 0.7671 | 0.7890 |
| **Kidney Disease (CKD)** | `new_model.csv` (320 / 80) | **SVM (RBF)** | 0.9873 | 97.50% | 96.00% | 100.00% | 0.9796 | 0.9973 |
| **NHANES Cardiometabolic** | NHANES Cycle 8 (4,464 / 1,117) | **Random Forest (Balanced)** | 0.4371 | 71.44% | 73.68% | 71.04% | 0.4413 | 0.8005 |
| **Obesity Classification** | *Pending CSV* | **PENDING** | — | — | — | — | — | — |
| **Blood Cell Cancer** | *Pending Image Folder* | **PENDING** | — | — | — | — | — | — |

## Key Technical Notes
1. **Heart Disease:** Cleveland-only achieves higher test ROC-AUC (0.9448 vs 0.8894) because Cleveland has minimal missingness, whereas Hungarian/VA/Switzerland lack `ca`/`thal`/`chol` in 25–100% of records.
2. **Liver Disease Minority-Class Protection:** Selecting by Macro-F1 rejected calibrated SVM (which collapsed to 3.0% specificity) and selected `Random Forest (Balanced)` with **72.73% specificity** and **69.14% sensitivity**.
3. **Kidney Disease Caveat:** `new_model.csv` was pre-imputed with global means prior to release, which contributes to the high 97.50% test accuracy.
