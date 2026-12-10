# Task 9.1 – User ML Projects Integration Report (`USER_ML_PROJECTS_INTEGRATION_REPORT.md`)

**Project:** MediAssist AI (`D:\python_ml_project`)  
**Notebooks Stored In:** `data/user_ml_projects/notebooks/`  
**Metadata Registry:** `data/user_ml_projects/metadata/projects.json`  
**Isolated Candidate Artifacts:** `experiments/user_projects/` (production `models/` untouched)

---

## 1. Integrated Projects & Availability Status

| Project ID | Project Name | Notebook | Notebook Available | Raw Dataset Available | Reproducible Pipeline | Evaluation Status |
|---|---|---|---|---|---|---|
| `blood_cell_classification` | Blood Cell Image Classification | `blood-cell-cancer-detection(1).ipynb` | `True` | `False` (image dir & `Bloods.h5` missing locally) | `False` (TensorFlow offline training) | `notebook_available_dataset_missing` |
| `obesity_classification` | Obesity Level Classification | `obesity-level-classification-with-99-accuracy(1).ipynb` | `True` | `False` (`ObesityDataSet_raw_and_data_sinthetic.csv` missing locally) | `True` (Stratified split + Pipeline) | `notebook_available_dataset_missing` |
| `pima_diabetes` | PIMA Indians Diabetes | `pima-indians-diabetes(1).ipynb` | `True` | `True` (`data/processed/pima_diabetes_clean.csv`) | `True` (Zero-masked Median Imputer + StandardScaler in training folds) | `evaluated_candidate_isolated` |

---

## 2. Leakage Fixes & Safety Controls

- **PIMA Indians Diabetes:** The original notebook applied target-group median imputation before splitting. `user_ml_projects_service.py` masks zero-coded missing values (`Glucose`, `BloodPressure`, `SkinThickness`, `Insulin`, `BMI`) and fits `SimpleImputer(strategy="median")` + `StandardScaler()` strictly inside Scikit-learn `Pipeline` training folds after `train_test_split(..., stratify=y)`.
- **Obesity Level Classification:** Replaces full-dataset evaluation with stratified train/test splitting and `ColumnTransformer` preprocessing fitted strictly on training data.
- **Blood Cell Image Classification:** Named **Blood Cell Image Classification** (does not claim cancer/leukemia diagnosis). Supports safe `.zip` upload rejecting path traversal (`..`) and executable extensions.
- **Production Isolation:** Candidate `.joblib` artifacts are saved under `experiments/user_projects/{project_id}/` and never overwrite `models/`.
