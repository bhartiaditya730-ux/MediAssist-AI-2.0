# Task 28 – Regression Testing Report

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Date:** 2026-12-08  
**Environment:** Windows 11, Python 3.12 (`.\venv\Scripts\python.exe`), FastAPI (`127.0.0.1:8000`), Streamlit (`127.0.0.1:8501`), MySQL 8.0 (`3307`)

---

## 1. Executed Checks & Results

| Check | Command | Exit | Result | Classification |
|---|---|---:|---|---|
| **Python Compilation (`compileall`)** | `.\venv\Scripts\python.exe -m compileall -q backend frontend` | `0` | `COMPILEALL_EXIT=0` | **PASS** |
| **Streamlit AppTests (19 tests)** | `run_task13_apptest_and_db.py` (`task-4097`) | `0` | `APPTEST_TOTAL=19 | FAILURES=0` | **PASS** |
| **Database Integrity (18 FKs)** | `run_task13_apptest_and_db.py` (`task-4097`) | `0` | `TOTAL_FKS=18 | TOTAL_ORPHANS=0` | **PASS** |
| **6 Prod Models & Blood Cell Inference** | `run_task13_apptest_and_db.py` (`task-4097`) | `0` | `PROD_MODELS_LOADED=6`; 8-class blood cell `prob_sum=1.000000` | **PASS** |
| **Playwright 4-Viewport QA** | `run_task13_playwright_qa.py` (`task-4101`) | `0` | `19/19` screens passed; `OVERFLOWS: []`; `BROKEN_IMGS: 0`; `PAGE_ERRORS: []` | **PASS** |
| **9 Task 28 Screenshots** | Playwright Edge (`task-4105`) | `0` | `TASK28_SCREENSHOTS_9_OK` in `qa_screenshots/task28/` | **PASS** |
| **Core Full-Stack Lifecycle E2E** | `test_new_lifecycle_e2e.py` (`task-4106`) | `0` | `15/15 PASSED` | **PASS** |
| **Doctor & Admin Portals E2E** | `test_doctor_admin_portals_e2e.py` (`task-4106`) | `0` | `12/12` + `3` AppTests `[PASS]` | **PASS** |
| **Security Hardening E2E** | `test_security_hardening_e2e.py` (`task-4106`) | `0` | `6/6` `[PASS]` | **PASS** |
| **Blood Cell CNN & Grad-CAM E2E** | `test_advanced_blood_cell_e2e.py` (`task-4106`) | `0` | `ALL TASK 19 ADVANCED BLOOD CELL TESTS PASSED` | **PASS** |
| **AI Chatbot E2E (Standalone)** | `test_chatbot_e2e.py` (`task-4114`) | `0` | `ALL CHATBOT TESTS PASSED SUCCESSFULLY.` (`mode=live_llm`, A–E) | **PASS** |

*(Note: When `test_chatbot_e2e.py` initially ran inside `task-4106` concurrently with Playwright Edge `task-4105`, it hit Windows paging-file `os error 1455`; re-running standalone in `task-4114` passed cleanly.)*
