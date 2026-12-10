# Models Directory — MediAssist AI 2.0

Binary model artifacts (`*.joblib`, `*.pt`, `*.safetensors`, `*.pkl`, `*.h5`) are excluded from Git via `.gitignore` to respect repository size limits (GitHub's 100 MB file cap) and third-party licensing.

## Active Production Models (`models/`)
- `diabetes_pima/` — PIMA Diabetes Screening (`Logistic Regression v2.0.0`, 8 features, Test Acc `0.7078`, ROC-AUC `0.8130`)
- `heart_disease/` — Combined Heart Disease Screening (13 features)
- `heart_disease_cleveland/` — Cleveland Heart Disease Screening (13 features)
- `kidney_disease/` — Chronic Kidney Disease Screening (`SVM RBF`, 13 features, Test Acc `0.9750`, ROC-AUC `0.9973`)
- `liver_disease/` — Indian Liver Patient Dataset (ILPD) Screening (10 features)
- `nhanes_cardiometabolic/` — NHANES Cardiometabolic Risk Screening (8 features)

## Isolated Experimental Candidates (`models/experimental/`)
- `diabetes/` — Task 29 leakage-free LR (`0.7078` acc) & balanced RF (`0.7208` acc, `0.8178` ROC-AUC)
- `kidney/` — Task 29 ColumnTransformer LR (`0.9750` acc) & balanced RF (`1.0000` acc on `n=80` split)
- `blood_cell/` — Task 29 6-class `ResNet18` (`0.8225` acc, `0.7918` macro-F1; excludes `ig` & `neutrophil`)

## Pending / Blocked Modules
- `obesity_classification` — **BLOCKED / NOT TESTED** (`ObesityDataSet_raw_and_data_sinthetic.csv` not distributed; endpoint returns HTTP `503`).

See [MODEL_AND_DATASET_PUBLICATION_GUIDE.md](../documentation/MODEL_AND_DATASET_PUBLICATION_GUIDE.md) and [ML_MODEL_DOCUMENTATION.md](../documentation/ML_MODEL_DOCUMENTATION.md) for full details and reproduction scripts.
