# Task 9 – Pre-Implementation Audit (`TASK_9_PRE_IMPLEMENTATION_AUDIT.md`)

**Project:** MediAssist AI (`D:\python_ml_project`)  
**Scope:** Complete read-only audit prior to Gemini API integration, four-feature verification/repair, and Dynamic Dataset Upload & Management.

---

## 1. Feature Audit Matrix

| Feature | Existing Functionality | Broken / Missing Functionality | Root Cause | Required Fix |
|---|---|---|---|---|
| **1. AI Healthcare Chatbot** | FAISS + `all-MiniLM-L6-v2` RAG (`rag_service.py`, `embedding_service.py`), `safety_service.py`, `chat_storage.py`, authenticated prediction history, OpenAI-compatible HTTP client (`_call_openai_compatible_llm`) | No Google Gemini API support (`google-genai` not installed; `GEMINI_API_KEY` / `GEMINI_MODEL` / `LLM_PROVIDER=gemini` not handled); fallback does not surface clear `llm_error` / `config_error` state when an invalid key or API timeout occurs | `chatbot_service.py` only checks `LLM_API_KEY` / `OPENAI_API_KEY` and calls `{base_url}/chat/completions` | Install `google-genai` in `venv`, support `LLM_PROVIDER=gemini` + `GEMINI_API_KEY` + `GEMINI_MODEL` (preserving `LLM_*` compatibility), add safe error/fallback reporting without exposing secrets, update `.env.example`, `requirements.txt`, and UI status banner |
| **2. ML Model Comparison & Analytics** | `6` built-in datasets, `6` Scikit-learn algorithms (+ optional xgboost), `12` Plotly/Matplotlib chart helpers (`ml_comparison_charts.py`), `experiments/` sandbox, MySQL history + delete confirmation | No Dynamic Dataset Upload & Management (users cannot upload custom CSV datasets, validate target columns, or manage uploaded datasets for comparison) | `ml_comparison.py` / `ml_comparison_service.py` only enumerate hardcoded `DATASET_REGISTRY` | Add safe Dynamic Dataset Upload & Management (CSV validation, target column & class-balance checks, isolated upload storage, `experiments/` isolation, never modifying `models/`) |
| **3. Smart Hospital Finder** | Multi-filter search (`city`, `area`, `pin_code`, `specialty`, `emergency_services`, `verification_status`, Haversine radius), specialty guide, `DEMO DATA (UNVERIFIED)` badges | None observed in live API checks (`200 OK` across all filter probes; missing coordinates safely return `0` radius matches) | — | Re-verify all UI & API filters and empty/error states in Task 9 regression |
| **4. Doctor & Admin Portals** | Doctor registration (`pending`), Admin approval/rejection/suspension, assignment requests, patient consent approve/reject/revoke, consultations, user management, KB re-ingestion, ML governance, audit log filtering/export | None observed in live checks (`test_doctor_admin_portals_e2e.py` `12/12` passing) | — | Re-verify complete Doctor & Admin workflows after Task 9 changes |

---

## 2. Implementation Plan

1. **Phase 2 – Gemini API Integration:**
   - Install `google-genai` in `.\venv\Scripts\python.exe` and add to `requirements.txt`.
   - Update `backend/services/chatbot_service.py`, `backend/routes/chatbot.py`, `frontend/components/chatbot_components.py`, `frontend/pages/ai_chatbot.py`, and `.env.example` to support `LLM_PROVIDER=gemini`, `GEMINI_API_KEY`, `GEMINI_MODEL` (defaulting to a verified supported model e.g. `gemini-2.5-flash` when configured), strict system safety instructions, and reliable retrieval-only fallback on missing/invalid/failing keys.
   - Test all Phase 2.6 scenarios and document in `documentation/TASK_9_GEMINI_CHATBOT_REPORT.md`.
2. **Phase 3 & Dynamic Dataset Upload:**
   - Repair/verify all 4 features and implement Dynamic Dataset Upload & Management in `backend/services/ml_comparison_service.py`, `backend/routes/ml_comparison.py`, and `frontend/pages/ml_comparison.py`.
3. **Final Regression:**
   - Run all 6 E2E suites, all 16 Streamlit `AppTest` pages, and DB integrity checks.
