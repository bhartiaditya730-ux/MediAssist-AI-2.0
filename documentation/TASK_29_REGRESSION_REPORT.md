# Task 29 — Complete Regression & QA Report

**Project:** MediAssist AI (`D:\python_ml_project`)  
**Date:** 2026-12-09  
**Overall Regression Status:** **PASS** (All production, security, RBAC, chatbot, E2E, and 4-viewport Playwright checks passed after final edits; Obesity remains `BLOCKED / NOT TESTED` due to missing CSV)

---

## 1. Summary of Checks Executed After Final Edits

| Check | Command / Script | Result | Details |
|---|---|---|---|
| **Python Bytecode Compile** | `.\venv\Scripts\python.exe -m compileall -q backend frontend scripts` | **PASS** | Exit code `0` across all backend, frontend, and script modules |
| **Streamlit AppTests + Prod Models + DB FK Integrity** | `run_task13_apptest_and_db.py` (`task-4330`) | **PASS** | `19/19` AppTests (`FAILURES=0`), `6/6` production models loaded, `8`-class blood cell inference (`prob_sum=1.000000`), `18/18` MySQL FKs (`0` orphans) |
| **Independent Experimental Model Verification** | `verify_experimental_models.py` | **PASS** | Independent `joblib.load` of Diabetes & Kidney (`model`, `LR`, `RF`) via `backend.services.ml_transformers.ZeroToNaNTransformer`; independent `torch.load` of `resnet18_6class.pt` predicting all 6 classes with `ProbSum=1.000000` |
| **Task 29 Isolated Endpoints E2E** | `verify_task29_endpoints_e2e.py` | **PASS** | `GET /api/prediction/experimental/models` (`200`), `POST /api/prediction/experimental/predict` (diabetes & kidney `200`), `POST /api/blood-cell-advanced/experimental-6class/predict` (`200`), production `obesity_classification` (`503`) |
| **Advanced Blood Cell 8-Class E2E** | `test_advanced_blood_cell_e2e.py` (`task-4353`) | **PASS** | Exit code `0`; `mlp_baseline`, `custom_cnn`, `resnet18`, `efficientnet_b0`, Grad-CAM, 401/403/422/503 guards all verified |
| **Core Lifecycle E2E** | `test_new_lifecycle_e2e.py` (`task-4357`) | **PASS** | `15/15 PASSED` (all 6 active prod models, 2 pending `503` guards, strict `422`/`403`, MySQL persistence, regressions) |
| **Doctor & Admin Portals RBAC E2E** | `test_doctor_admin_portals_e2e.py` (`task-4357`) | **PASS** | `25/25` RBAC/consent/approval/IDOR/SQLi/logout checks + 3 portal AppTests passed |
| **Security Hardening E2E** | `test_security_hardening_e2e.py` (`task-4357`) | **PASS** | `6/6` security hardening & token revocation checks passed |
| **Chatbot & RAG E2E** | `test_chatbot_e2e.py` (`task-4361`) | **PASS** | Exit code `0`; `mode=live_llm` (`gemini-2.5-flash`), RAG ingestion/citations, fallback mode, safety guardrails, and AppTest passed |
| **Playwright 4-Viewport Visual & Interactive QA** | `run_task13_playwright_qa.py` (`task-4392`) | **PASS** | Exit code `0`; `19/19` screens across desktop (`1440x900`), laptop (`1366x768`), tablet (`768x1024`), mobile (`390x844`), `OVERFLOWS=[]`, `BROKEN_IMGS=0`, `PAGE_ERRORS=[]` |

---

## 2. Issues Caught & Resolved During Verification
1. **Unpickling Dependency (`ZeroToNaNTransformer`):** Initial independent verification (`task-4251`) failed with `AttributeError: Can't get attribute 'ZeroToNaNTransformer' on <module '__main__'>` because the transformer was defined in `scripts/training/train_diabetes.py`. Extracted `ZeroToNaNTransformer` to `backend/services/ml_transformers.py` and re-trained `models/experimental/diabetes/` so `.joblib` artifacts load independently.
2. **PyTorch Checkpoint Schema (`resnet18_6class.pt`):** Initial load test expected `head_state_dict`, whereas `train_blood_cell.py` saved the full ResNet18 `state_dict` (`conv1..fc.1`). Updated `backend/services/experimental_models_service.py` and verified independent inference across all 6 classes (`basophil`, `eosinophil`, `erythroblast`, `lymphocyte`, `monocyte`, `platelet`) with `ProbSum=1.000000`.
3. **Transient Playwright Navigation Timing (`task-4366`):** First Playwright run timed out waiting for `My Trained ML Projects` after a transient Gemini `503` fallback on the preceding chatbot step; immediate rerun (`task-4392`) passed all `19/19` screens with `0` errors.
