# GitHub Project Audit — MediAssist AI 2.0

**Project Path:** `D:\python_ml_project`  
**Target GitHub Repository:** `https://github.com/bhartiaditya730-ux/MediAssist-AI-2.0` (`PUBLIC`, `MIT License`, default branch `main`)  
**Audit Date:** 2026-12-10

---

## 1. Architecture & Directory Inventory
- **Backend (`backend/`):** FastAPI (`backend/main.py`), `17` route modules (`admin`, `blood_cell_advanced`, `chatbot`, `consent`, `dnn_experiments`, `doctor`, `health`, `hospitals`, `medical_nlp`, `medicines`, `ml_comparison`, `precautions`, `prediction`, `transformer_nlp`, `users`, `wellness`, `xai`) and `38` service modules.
- **Frontend (`frontend/`):** Streamlit multipage UI (`frontend/app.py`), `18` page modules + shared components (`frontend/components/`).
- **Database (`database/`):** MySQL 8.0 schema DDL (`database/healthcare_database.sql`, 20 tables, 18 foreign keys) + initialization/migration scripts (`init_db.py`, `migrate_hospitals.py`, `migrate_rbac_portals.py`).
- **Models (`models/`):**
  - 6 active production scikit-learn pipelines (`diabetes_pima`, `heart_disease`, `heart_disease_cleveland`, `kidney_disease`, `liver_disease`, `nhanes_cardiometabolic`).
  - Task 29 isolated experimental candidates (`models/experimental/diabetes/`, `kidney/`, `blood_cell/`).
  - Pending: `obesity_classification` (dataset missing -> HTTP `503`), `blood_cell_cancer` (handled via `advanced_blood_cell_classification` 8-class pipeline).
- **Experiments (`experiments/user_projects/`):**
  - `advanced_blood_cell_classification` (8-class MLP, Custom CNN, ResNet18, EfficientNet-B0 + Grad-CAM).
  - `transformer_healthcare_nlp` (PubMedBERT classifier & NER checkpoints — `~415–418 MB` `.safetensors` files exceed GitHub's 100 MB limit and must be excluded from Git).
- **Scripts & Tests:** Reproducible training scripts (`scripts/training/`), RAG ingestion (`scripts/ingest_chatbot_knowledge.py`), chatbot evaluation (`scripts/evaluate_chatbot.py`), and `18` root-level `test_*.py` E2E/integration suites.
- **Git Status:** No existing `.git` directory (`gh` CLI `v2.67.0` authenticated as `bhartiaditya730-ux`; target repo `MediAssist-AI-2.0` does not yet exist on GitHub).

---

## 2. Feature Readiness Classification

| Category | Status | Notes |
|---|---|---|
| Core 6 Tabular ML Disease Screening Models | **Production / Verified** | Validated clinical bounds, MySQL history persistence |
| Auth, JWT, RBAC, Consent, Doctor & Admin Portals | **Production / Verified** | Token revocation, patient consent, audit logging |
| Gemini 2.5 Flash + FAISS RAG Chatbot | **Production / Verified** | Live `models.generate_content` + retrieval fallback + safety guardrails |
| ML Comparison, PyTorch DNN, SHAP & LIME XAI | **Implemented / Verified** | Isolated experimentation sandbox (`experiments/`) |
| Blood Cell 8-Class (MLP/CNN/ResNet18/EfficientNet-B0) + Grad-CAM | **Implemented / Verified** | Candidate isolated under `experiments/user_projects/` |
| Medical NLP & PubMedBERT Transformer NLP | **Implemented / Local Weights** | Weights (`~1.25 GB` total) excluded from Git (>100 MB) |
| Task 29 Experimental Diabetes, Kidney, Blood Cell 6-Class | **Experimental / Isolated** | Exposed via isolated `/experimental/*` routes; not auto-promoted |
| Obesity Level Classification | **BLOCKED / NOT TESTED** | `ObesityDataSet_raw_and_data_sinthetic.csv` not present; returns HTTP `503` |

---

## 3. Publication Risks Identified
1. **Exposed API Key in `.env.example` (Line 39):** Contained a real Gemini API key string (`AQ.Ab8...`). **Must be sanitized and rotated.**
2. **Large Model Files (>100 MB):** Three `model.safetensors` files (`415–418 MB`) in `experiments/user_projects/transformer_healthcare_nlp/` exceed GitHub's 100 MB limit.
3. **Private/Local Artifacts:** `.env`, `backups/*.sql`, `DEMO_CREDENTIALS.local.md`, `data/raw/`, `data/incoming/`, `data/staging/`, `qa_screenshots/`, and `venv/` must remain excluded via `.gitignore`.
