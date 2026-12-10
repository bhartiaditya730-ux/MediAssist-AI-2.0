# Task 17 – Final Acceptance Report (Explainable AI with SHAP & LIME)

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Acceptance Date:** 2026-12-07  
**Overall Acceptance Status:** **PASS**

---

## 1. Initial Audit & Dependencies

- Audited all 6 active production pipelines (`models/*/model.joblib`) and 2 pending registry entries (`obesity_classification`, `blood_cell_cancer`).
- Installed `shap==0.54.1` and `lime==0.2.0.1` in `venv` without upgrading existing core dependencies (`numpy 2.5.4`, `pandas 3.1.1`, `scikit-learn 1.9.1`, `torch 2.15.0+cpu`).

## 2. Test Execution & Regression Summary

| Test / Suite | Command | Executed | Passed / Failed | Exit Code |
| --- | --- | --- | --- | ---: |
| Python Compilation | `py_compile` across `backend/**/*.py`, `frontend/**/*.py` | Yes | `82` / `0` | `0` |
| Task 17 XAI Suite | `.\venv\Scripts\python.exe -u test_xai_e2e.py` | Yes | All checks / `0` | `0` |
| Playwright XAI UI | `PLAYWRIGHT_XAI_UI` on `🔍 Explainable AI (SHAP & LIME)` | Yes | `1` / `0` (`page_errors: []`) | `0` |
| Task 15 DNN Suite | `.\venv\Scripts\python.exe -u test_dnn_experiments_e2e.py` | Yes | All checks / `0` | `0` |
| Task 16 Medical NLP Suite | `.\venv\Scripts\python.exe -u test_medical_nlp_e2e.py` | Yes | All checks / `0` | `0` |
| Existing 6 E2E Suites | `run_task4_1_final_checks.py` | Yes | `50` pass lines (`6/6` suites) / `0` | `0` |
| Streamlit `AppTest` | `run_task13_apptest_and_db.py` | Yes | `17` / `0` | `0` |
| Production Models | `load_model(...)` on all 6 active models | Yes | `6` / `0` | `0` |
| MySQL Integrity | 18-FK orphan audit + 7 original users | Yes | `0` orphans, `7/7` intact | `0` |

## 3. Visual Evidence

- Screenshot captured during Playwright E2E run: `documentation/browser_test_screenshots/task17_xai_shap_lime.png`

## 4. Known Limitations & Blocked/Untested Items

- **Known Limitations:** `heart_disease`, `heart_disease_cleveland`, and `kidney_disease` use `CalibratedClassifierCV(SVC)` and therefore use bounded-background `KernelExplainer` (`n=35`); `obesity_classification` and `blood_cell_cancer` remain unsupported in tabular XAI (`pending`). Explanations describe model feature attribution only and do not establish medical causation or clinical validation.
- **Blocked / Untested Items:** `0` blocked, `0` untested for Task 17 scope.
