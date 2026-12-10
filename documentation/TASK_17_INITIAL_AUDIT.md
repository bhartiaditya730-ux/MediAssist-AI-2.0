# Task 17 – Initial Project Audit (Explainable AI with SHAP & LIME)

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Audit Date:** 2026-12-07

---

## 1. Environment & Dependency Audit

| Package | Status Before Task 17 | Notes |
| --- | --- | --- |
| `shap` | `NOT_INSTALLED` | To be installed in `venv` (Python 3.12 compatible) |
| `lime` | `NOT_INSTALLED` | To be installed in `venv` (Python 3.12 compatible) |
| `numpy` | `2.5.4` | Installed |
| `pandas` | `3.1.1` | Installed |
| `scikit-learn` | `1.9.1` | Installed |
| `matplotlib` | `3.11.2` | Installed |
| `plotly` | `7.2.0` | Installed |
| `joblib` | `1.6.0` | Installed |

---

## 2. Production ML Pipeline Compatibility Matrix

All 6 active production models reside in `models/<model_id>/model.joblib` as `sklearn.pipeline.Pipeline([('preprocessor', ColumnTransformer), ('classifier', ...)])` with `predict_proba=True`.

| Model ID | Classifier | Preprocessing | Features | Task | SHAP Explainer Strategy | LIME Support |
| --- | --- | --- | ---: | --- | --- | --- |
| `diabetes_pima` | `LogisticRegression` | `ColumnTransformer` | 8 | Binary (`0`, `1`) | `LinearExplainer` (exact, fast) | `LimeTabularExplainer` |
| `liver_disease` | `RandomForestClassifier` | `ColumnTransformer` (num + `gender`) | 10 | Binary (`0`, `1`) | `TreeExplainer` (exact, fast) | `LimeTabularExplainer` |
| `nhanes_cardiometabolic` | `RandomForestClassifier` | `ColumnTransformer` (num + `gender`) | 8 | Binary (`0`, `1`) | `TreeExplainer` (exact, fast) | `LimeTabularExplainer` |
| `heart_disease` | `CalibratedClassifierCV` (`SVC` RBF) | `ColumnTransformer` | 13 | Binary (`0`, `1`) | `KernelExplainer` (small background `n=40`) | `LimeTabularExplainer` |
| `heart_disease_cleveland` | `CalibratedClassifierCV` (`SVC` RBF) | `ColumnTransformer` | 13 | Binary (`0`, `1`) | `KernelExplainer` (small background `n=40`) | `LimeTabularExplainer` |
| `kidney_disease` | `CalibratedClassifierCV` (`SVC` RBF) | `ColumnTransformer` | 13 | Binary (`0`, `1`) | `KernelExplainer` (small background `n=40`) | `LimeTabularExplainer` |
| `obesity_classification` | `pending` | N/A | 0 | N/A | Unsupported (`pending`) | Unsupported (`pending`) |
| `blood_cell_cancer` | `pending` (tabular registry) | N/A | 0 | N/A | Unsupported in tabular registry | Unsupported in tabular registry |

---

## 3. Architecture & Governance Notes

- Production `models/` artifacts must remain strictly read-only.
- Cached XAI explainers, background references, and metadata will be isolated under `experiments/user_projects/explainable_ai/`.
- Existing `/api/prediction/*` contracts and prediction outputs must remain 100% unchanged.
