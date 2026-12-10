# MediAssist AI – Complete Project Understanding & Viva Study Guide

**Prepared for:** 2nd-Year BTech AIML Project Demonstration & Viva Voce  
**Project Directory:** `D:\python_ml_project`  
**Note:** No application code was modified; all metrics and behaviors below are verified directly from the live codebase and test outputs.

---

## 1. Project Explained From Zero (Simple English)

- **What is MediAssist AI?** An academic, full-stack healthcare decision-support web platform where patients can log health intake records, run preliminary ML disease screenings, chat with a retrieval-grounded health assistant, search hospitals, and securely share records with verified doctors under explicit consent.
- **What problem does it solve?** It bridges fragmented health tools by combining disease risk estimation, trustworthy public-health Q&A, hospital discovery, and consent-based doctor-patient collaboration in one role-secured system.
- **Intended Users:**
  1. **Patients (`patient`):** Health intake, ML disease screening, RAG chatbot, hospital finder, doctor consent management.
  2. **Doctors (`doctor`):** Admin-verified clinicians who request patient consent, view approved records, and write consultation notes.
  3. **Administrators (`admin`):** System governance (user activation, doctor verification, hospital curation, chatbot KB re-ingestion, ML governance, audit logs).
- **What makes it different from a basic healthcare website?**
  - Real trained Scikit-learn ML pipelines (not hardcoded if-else rules).
  - Real FAISS + SentenceTransformer RAG chatbot with prompt-injection & medical safety guardrails.
  - Real RBAC + MySQL persistent token revocation + patient-controlled consent gating.

### Key Technical Terms (Definition → Why Used → Where Used → Example)
- **FastAPI:** High-performance Python REST API framework (`backend/main.py`). Validates JSON payloads with Pydantic and exposes `/api/*` endpoints (e.g., `POST /api/prediction/predict`).
- **Streamlit:** Python web UI framework (`frontend/app.py` + `15` pages) for building interactive dashboards, forms, and Plotly charts quickly.
- **MySQL (`healthcare_db`, port `3307`):** Relational database (`20` tables, `18` FKs) storing users, health records, predictions, doctor profiles, assignments/consent, consultations, chat history, and revoked tokens.
- **RBAC (Role-Based Access Control):** Restricts actions by `patient`, `doctor`, or `admin` role (`backend/services/rbac_service.py`). Example: a `patient` calling `GET /api/admin/dashboard` receives `403 Forbidden`.
- **HMAC-SHA256 Bearer Token & `revoked_tokens`:** Signed session token sent in `Authorization: Bearer <token>`. On logout, its `jti` is saved in MySQL `revoked_tokens` so it stays blocked (`401`) even after a backend restart.
- **RAG (Retrieval-Augmented Generation):** Searches a trusted vector knowledge base (FAISS) before answering so responses cite real WHO/CDC/NIH/MedlinePlus passages instead of guessing.

---

## 2. Complete System Architecture

```mermaid
flowchart LR
    U[User: Patient / Doctor / Admin] --> ST[Streamlit Frontend<br/>16 Pages + Shared Components]
    ST -->|Authorization: Bearer Token| FA[FastAPI Backend<br/>12 Route Modules]
    FA --> AUTH[RBAC & Persistent Revocation<br/>rbac_service.py]
    AUTH --> SVC[13 Backend Services]
    SVC --> DB[(MySQL 8.0.45<br/>healthcare_db: 20 Tables)]
    SVC --> ML[6 Production ML Pipelines<br/>models/*.pkl]
    SVC --> RAG[FAISS Index + all-MiniLM-L6-v2<br/>data/chatbot_vectorstore/]
    SVC --> ST
```

### Core Workflows
1. **Authentication Flow:** Login (`POST /api/users/login`) → verify `bcrypt` password hash → issue HMAC-SHA256 token (`sub`, `role`, `jti`, `iat`, `exp`) → every protected route checks signature, `exp`, `is_active`, and MySQL `revoked_tokens`.
2. **Doctor & Consent Flow:** Doctor registers (`pending`) → Admin approves (`approved`) → Doctor requests assignment (`pending`) → Patient approves consent (`approved`) → Doctor reads `GET /api/doctor/patients/{id}/records` (`200`) → Patient revokes consent (`revoked`) → Doctor immediately blocked (`403`).

---

## 3. Six Production Machine Learning Pipelines (Verified Live Metrics)

| Model Key | Disease / Risk Estimated | Accuracy | Precision | Recall (Sensitivity) | F1-Score | ROC-AUC |
|---|---|---:|---:|---:|---:|---:|
| `heart_disease` | Heart Disease (Combined Multi-Cohort) | `0.7989` | `0.7876` | `0.8725` | `0.8279` | `0.8894` |
| `heart_disease_cleveland` | Heart Disease (Cleveland Cohort) | `0.8525` | `0.8065` | `0.8929` | `0.8475` | `0.9448` |
| `diabetes_pima` | PIMA Diabetes Screening | `0.7078` | `0.6000` | `0.5000` | `0.5455` | `0.8130` |
| `liver_disease` | Liver Disease (ILPD) | `0.7018` | `0.8615` | `0.6914` | `0.7671` | `0.7890` |
| `kidney_disease` | Chronic Kidney Disease (CKD) | `0.9750` | `1.0000` | `0.9600` | `0.9796` | `0.9973` |
| `nhanes_cardiometabolic` | NHANES 2013–2014 Adult Diabetes Risk | `0.7144` | `0.3150` | `0.7368` | `0.4413` | `0.8005` |

*(Note: `obesity_classification` and `blood_cell_cancer` remain in `pending` state awaiting companion datasets; production models in `models/` are isolated from the `experiments/` comparison sandbox.)*

### Essential ML Concepts for Viva
- **Algorithms Supported in ML Comparison:** Logistic Regression (linear boundary + probability), Decision Tree (interpretable rule splits), Random Forest (bagged ensemble of trees), SVM (maximum-margin hyperplane with RBF kernel), KNN (distance-based voting), Gradient Boosting (sequential residual-correcting trees).
- **Metrics:**
  - **Accuracy:** `(TP + TN) / Total` (can mislead on imbalanced datasets like NHANES).
  - **Precision:** `TP / (TP + FP)` (how many predicted positives are truly positive).
  - **Recall (Sensitivity):** `TP / (TP + FN)` (critical in healthcare so sick patients are not missed).
  - **F1-Score:** Harmonic mean of Precision and Recall.
  - **Confusion Matrix:** `[[TN, FP], [FN, TP]]`.
- **Cross-Validation, Overfitting, Data Leakage & Tuning:**
  - **Stratified K-Fold CV** preserves class ratios across folds.
  - **Overfitting** = high train score, poor test score; **Underfitting** = poor on both.
  - **Data Leakage** = leaking test-set statistics (e.g., scaling before train/test split) into training; prevented via Scikit-learn `Pipeline`.
  - **Hyperparameter Tuning:** `GridSearchCV` / `RandomizedSearchCV` in `ml_comparison_service.py`.

---

## 4. AI Healthcare Chatbot & RAG (`embedding_service.py`, `rag_service.py`, `chatbot_service.py`, `safety_service.py`, `chat_storage.py`)

- **Current Operating Mode:** **Retrieval-Only Fallback Mode** (`mode: "retrieval_fallback"` when `LLM_API_KEY` is unset). It does **not** claim live LLM generation; it retrieves top-k (`top_k=3`, `min_score=0.25`) passages from the FAISS index (`data/chatbot_vectorstore/index.faiss` + `chunks.json`) and cites WHO/CDC/NIH/MedlinePlus URLs.
- **Module Roles:**
  1. `embedding_service.py`: Loads & caches `all-MiniLM-L6-v2` (`@lru_cache(maxsize=1)`) and encodes text into L2-normalized `float32` vectors.
  2. `rag_service.py`: Loads `index.faiss` + `chunks.json`, runs vector similarity search, and sanitizes chunks with `sanitize_chunk_text()`.
  3. `safety_service.py`: Blocks prompt injections (`ignore previous instructions`), diagnosis/prescription demands, and redirects emergency symptoms (`chest pain`, `difficulty breathing`, `stroke`) to emergency care, appending `MEDICAL_DISCLAIMER`.
  4. `chatbot_service.py`: Detects prediction-explanation intent (`_detect_prediction_intent`) and queries strictly `WHERE user_id = %s` (`fetch_user_prediction_record`) so users only see their own predictions.
  5. `chat_storage.py`: Persists `chat_sessions` and `chat_messages` (with `source_metadata`) in MySQL with user ownership checks.
