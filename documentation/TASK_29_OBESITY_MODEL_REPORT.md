# Task 29 — Obesity Classification Model Report

**Status:** `BLOCKED / NOT TESTED`  
**Production System Impact:** None (`obesity_classification` remains `pending` / HTTP `503` in `models/model_registry.json`)

## 1. Blocker Summary
Per `obesity-level-classification-with-99-accuracy.ipynb`, the Obesity Level Classification workflow requires the dataset file:
- `ObesityDataSet_raw_and_data_sinthetic.csv` (17 columns, 2,111 rows, 7-class `NObeyesdad` target)

During Phase 1 dataset discovery (`documentation/TASK_29_DATASET_AUDIT_REPORT.md`), a full workspace scan confirmed that `ObesityDataSet_raw_and_data_sinthetic.csv` is **not present** anywhere under `D:\python_ml_project\data\`.

## 2. Strict Integrity Policy Applied
- No synthetic replacement dataset was generated.
- No fake or unverified `99%` accuracy metrics were fabricated or logged.
- `models/model_registry.json` continues to mark `obesity_classification` as `status: "pending"` with `reason: "Dataset missing"`, and `/api/prediction/predict` continues to return HTTP `503` if called for `obesity_classification`.

## 3. Unblock Procedure
Once `ObesityDataSet_raw_and_data_sinthetic.csv` is placed under `data/raw/ObesityDataSet_raw_and_data_sinthetic.csv`:
1. Implement `scripts/training/train_obesity.py` using leakage-free `ColumnTransformer` preprocessing (`StandardScaler` + `OneHotEncoder(handle_unknown='ignore')`) fit exclusively on the stratified training split, with `StratifiedKFold` cross-validation and untouched test-set evaluation.
2. Save experimental artifacts under `models/experimental/obesity/`.
3. Evaluate without data leakage (and without overclaiming notebook accuracy before local verification).
