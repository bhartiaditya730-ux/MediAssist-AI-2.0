# Task 16 – Initial Project Audit (Medical NLP & Intelligent Symptom Extraction)

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Audit Date:** 2026-12-07

---

## 1. Existing Architecture & Reusable Components

- **Backend (`backend/`):** FastAPI (`backend/main.py`) with 13 existing route modules (`users`, `health`, `prediction`, `medicines`, `precautions`, `wellness`, `hospitals`, `chatbot`, `ml_comparison`, `doctor`, `consent`, `admin`, `dnn_experiments`).
- **Authentication & RBAC (`backend/services/rbac_service.py`):** Bearer-token JWT verification via `Depends(get_current_user)` supporting `patient`, `doctor`, and `admin` roles, plus `revoked_tokens` table.
- **Safety Guardrails (`backend/services/safety_service.py`):** Reusable `MEDICAL_DISCLAIMER` and `check_input_safety(...)` for emergency-symptom triage and prompt-injection/diagnosis refusal.
- **Frontend (`frontend/`):** Streamlit (`app.py` + 15 pages in `frontend/pages/`) with centralized navigation in `frontend/components/sidebar.py` (`PATIENT_NAV_ITEMS`, `DOCTOR_NAV_ITEMS`, `ADMIN_NAV_ITEMS`) and API helpers (`api_get`, `api_post`) in `frontend/components/api_client.py`.
- **Database (`healthcare_db`, port `3307`):** 20 MySQL tables, 18 foreign keys. No schema modification is required for Task 16 because extracted health descriptions are intentionally **not** auto-saved to the database.

---

## 2. Installed Python & NLP Dependencies (`venv`)

| Package | Status | Notes |
| --- | --- | --- |
| `re` (stdlib) | `2.2.1` | Deterministic regex & clause-scoped rule engine |
| `transformers` | `5.24.1` | Installed (no large external model downloads needed) |
| `sentence_transformers` | `6.3.0` | Installed (used by existing RAG chatbot) |
| `faiss` | `1.16.0` | Installed (used by existing RAG vectorstore) |
| `spacy` | `NOT_INSTALLED` | Not required; rule-based/regex NLP avoids large model downloads |
| `scispacy` | `NOT_INSTALLED` | Not required |
| `nltk` | `NOT_INSTALLED` | Not required |

---

## 3. Design Decision

Implement a modular, deterministic, offline **Rule-Based & Clause-Scoped Medical NLP Pipeline** across 5 backend services (`medical_text_preprocessing.py`, `medical_ner_service.py`, `negation_detection_service.py`, `symptom_extraction_service.py`, `medical_nlp_service.py`), an authenticated FastAPI router (`backend/routes/medical_nlp.py`), and a dedicated Streamlit page (`frontend/pages/medical_nlp.py`) registered in `frontend/components/sidebar.py`. No external APIs, no automatic diagnosis, and no raw health-text logging.
