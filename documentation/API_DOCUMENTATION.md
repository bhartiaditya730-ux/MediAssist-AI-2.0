# API Documentation — MediAssist AI 2.0

Interactive OpenAPI/Swagger docs are available at `http://127.0.0.1:8000/api/docs` when `ENABLE_API_DOCS=true`.

## Router Summary (`backend/routes/`)

| Prefix / Module | Key Capabilities | Auth |
|---|---|---|
| `/api/health`, `/api/ready` | Backend & MySQL readiness probes | Public |
| `/api/users` (`users.py`) | Registration, login (JWT), logout (token revocation), profile | Public login/reg; Bearer for profile/logout |
| `/api/prediction` (`prediction.py`) | `GET /models`, `POST /predict` (6 active + 2 pending `503`), `GET /history/{user_id}`, `GET /experimental/models`, `POST /experimental/predict` | Bearer + ownership/consent |
| `/api/blood-cell-advanced` (`blood_cell_advanced.py`) | 8-class `mlp_baseline`, `custom_cnn`, `resnet18`, `efficientnet_b0`, Grad-CAM, plus isolated `experimental-6class/predict` | Bearer + ownership |
| `/api/chatbot` (`chatbot.py`) | `/health`, `/sessions`, `/chat` (Gemini 2.5 Flash + FAISS RAG + safety guardrails + retrieval fallback) | User ownership |
| `/api/doctor`, `/api/patient`, `/api/admin` | Doctor approval workflow, patient assignments, explicit consent grant/revoke, clinical notes, audit logs | Strict RBAC (`patient`/`doctor`/`admin`) |
| `/api/ml-comparison`, `/api/dnn`, `/api/xai` | Fair stratified ML comparison, PyTorch DNN experiments, SHAP/LIME explanations | Bearer + ownership |
| `/api/medical-nlp`, `/api/transformer-nlp` | Symptom extraction, negation detection, PubMedBERT classification & NER | Bearer |
| `/api/hospitals`, `/api/medicines`, `/api/precautions`, `/api/wellness`, `/api/health` | Hospital finder, medicine/precaution/wellness lookup, health records | Bearer for personal records |
