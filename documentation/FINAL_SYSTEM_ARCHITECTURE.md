# MediAssist AI – Final System Architecture

## 1. Technology Stack
| Layer | Technology |
|---|---|
| Frontend | Streamlit (`frontend/app.py`, 15 subpages, shared `frontend/components/`) |
| Backend | FastAPI + Uvicorn (`backend/main.py`, 12 route modules, 13 services) |
| Database | MySQL Community Server 8.0.45 (`healthcare_db`, port `3307`, 20 tables, 18 FKs) |
| ML & Analytics | Scikit-learn, Pandas, NumPy, Plotly, Matplotlib, Seaborn |
| RAG Chatbot | Sentence Transformers (`all-MiniLM-L6-v2`) + FAISS (retrieval-only fallback when no external LLM key is set) |
| Security & Auth | HMAC-SHA256 Bearer tokens (`AUTH_SECRET_KEY`), bcrypt passwords, MySQL `revoked_tokens`, RBAC & patient consent |

## 2. Backend API Modules (`backend/routes/`)
- `/api/users/*` — Registration, login, logout (persistent `revoked_tokens`), profile.
- `/api/health/*` — Authenticated health intake save & clinical record retrieval (`authorize_patient_clinical_access`).
- `/api/prediction/*` — ML model registry, authenticated disease prediction, consent-gated history.
- `/api/chatbot/*` — RAG chat, session management, feedback, health check.
- `/api/ml-comparison/*` — Datasets, algorithms, CV/learning/calibration/threshold evaluation, experiment history.
- `/api/hospitals/*` — Multi-filter hospital search, disease-to-specialty mapping, Haversine distance.
- `/api/doctor/*`, `/api/patient/*`, `/api/admin/*` — Doctor verification, patient consent, consultations, admin governance, audit logs.
- `/api/medicines/*`, `/api/precautions/*`, `/api/wellness/*` — Educational healthcare references.
