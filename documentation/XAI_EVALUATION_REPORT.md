# Task 17 – XAI Evaluation & Reliability Report

**Important Distinction:** Model accuracy (test-set classification performance), explanation quality (SHAP additive consistency, LIME local fidelity $R^2$), explanation stability (reproducibility across runs), and clinical validity (requires prospective clinical trials — **not claimed here**) are distinct concepts.

---

## Observed XAI Reliability Results (`test_xai_e2e.py`)

| Model ID | SHAP Explainer | Additive Consistency Diff | LIME Local Fidelity ($R^2$) | Total Time (SHAP + LIME) | Prediction Consistency |
| --- | --- | ---: | ---: | ---: | --- |
| `diabetes_pima` | `LinearExplainer` | `0.000000` | `0.0477` | `0.0274s` | Exact match |
| `liver_disease` | `TreeExplainer` | `0.000000` | `0.0851` | `0.0583s` | Exact match |
| `nhanes_cardiometabolic` | `TreeExplainer` | `0.000000` | `0.1786` | `0.0717s` | Exact match |
| `heart_disease` | `KernelExplainer` | `0.000000` | `0.4845` | `0.1939s` | Exact match |
| `heart_disease_cleveland` | `KernelExplainer` | `0.000000` | `0.6577` | `0.1030s` | Exact match |
| `kidney_disease` | `KernelExplainer` | `0.000000` | `0.1845` | `0.0705s` | Exact match |

- **LIME Reproducibility:** Identical `contributions` verified across repeated runs with `random_state=42`.
- **Missing Values:** Verified `diabetes_pima` with `Insulin=None` and `requested_class=0`.
- **Unsupported Models:** `obesity_classification` and invalid/path-traversal `model_id`s cleanly rejected with HTTP `422`.
