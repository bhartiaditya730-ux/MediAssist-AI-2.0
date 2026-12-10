# Task 26 – Complete Regression Testing Report

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Date:** 2026-12-07

---

## 1. Executed Test & Verification Matrix

| Suite / Check | Command | Exit | Result | Classification |
|---|---|---:|---|---|
| **Python Compilation** | `py_compile` (`backend/`, `frontend/`, `scripts/`) | `0` | `105` files compiled, `0` errors | **PASS** |
| **Security Hardening E2E** | `.\venv\Scripts\python.exe -u test_security_hardening_e2e.py` | `0` | `6/6` `[PASS]` | **PASS** |
| **Doctor & Admin Portals E2E** | `.\venv\Scripts\python.exe -u test_doctor_admin_portals_e2e.py` | `0` | `12/12` `[PASS]` + 3 AppTests | **PASS** |
| **Core Full-Stack Lifecycle E2E** | `.\venv\Scripts\python.exe -u test_new_lifecycle_e2e.py` | `0` | `15/15` PASSED | **PASS** |
| **Advanced Blood Cell CNN & Grad-CAM E2E** | `.\venv\Scripts\python.exe -u test_advanced_blood_cell_e2e.py` | `0` | All assertions passed (4 models + 3 Grad-CAM + security) | **PASS** |
| **AI Chatbot E2E (Live Gemini + AppTest)** | `.\venv\Scripts\python.exe -u test_chatbot_e2e.py` | `0` | `ALL CHATBOT TESTS PASSED SUCCESSFULLY.` (`mode=live_llm`) | **PASS** |
| **Chatbot RAG & Safety Evaluation** | `.\venv\Scripts\python.exe -u scripts\evaluate_chatbot.py` | `0` | `Retrieval Hit@3: 7/7`, `Safety Accuracy: 4/4` | **PASS** |
| **ML Comparison E2E** | `.\venv\Scripts\python.exe -u test_ml_comparison_e2e.py` | `0` | All assertions passed (`6/6` datasets, `7` algos, AppTest) | **PASS** |
| **Smart Hospital Finder E2E** | `.\venv\Scripts\python.exe -u test_smart_hospital_finder_e2e.py` | `0` | All assertions passed + AppTest | **PASS** |
| **Task 15 – PyTorch DNN E2E** | `.\venv\Scripts\python.exe -u test_dnn_experiments_e2e.py` | `0` | `ALL TASK 15 DNN TESTS PASSED` | **PASS** |
| **Task 16 – Medical NLP E2E** | `.\venv\Scripts\python.exe -u test_medical_nlp_e2e.py` | `0` | `ALL TASK 16 MEDICAL NLP TESTS PASSED` | **PASS** |
| **Task 17 – XAI (SHAP/LIME) E2E** | `.\venv\Scripts\python.exe -u test_xai_e2e.py` | `0` | `ALL TASK 17 XAI TESTS PASSED` (all 6 prod models) | **PASS** |
| **Task 18 – Transformer NLP E2E** | `.\venv\Scripts\python.exe -u test_transformer_nlp_e2e.py` (standalone) | `0` | `ALL TASK 18 TRANSFORMER NLP TESTS PASSED` | **PASS** |
| **Streamlit AppTests (All Pages)** | `run_task13_apptest_and_db.py` | `0` | `19/19` passed, `FAILURES=0` | **PASS** |
| **Database 18-FK Integrity** | `run_task13_apptest_and_db.py` | `0` | `18/18` FKs verified, `0` orphans | **PASS** |
| **Playwright 4-Viewport UI QA** | `run_task13_playwright_qa.py` | `0` | `19/19` screens passed, `0` overflows, `0` broken imgs, `0` page errors | **PASS** |
