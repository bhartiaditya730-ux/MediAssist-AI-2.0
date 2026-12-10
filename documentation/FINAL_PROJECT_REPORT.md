# MediAssist AI – Final Academic Project Report (`FINAL_PROJECT_REPORT.md`)

**Project Title:** MediAssist AI – AI-Based Healthcare Assistance and Disease Prediction System  
**Project Directory:** `D:\python_ml_project`

---

## 1. Project Introduction
MediAssist AI is a full-stack academic healthcare decision-support web platform built for a second-year BTech AIML demonstration. It integrates multi-disease machine learning screening, a retrieval-augmented healthcare information assistant, a smart hospital directory, and role-based Patient, Doctor, and Administrator portals backed by MySQL.

## 2. Problem Statement
Patients often lack an accessible, unified educational tool to log symptoms, run preliminary multi-disease risk screenings, browse trustworthy public-health guidance, locate nearby hospitals, and selectively share records with verified doctors under explicit consent.

## 3. Objectives
- Provide validated Scikit-Learn disease screening pipelines with strict input validation and persistent history.
- Provide a retrieval-grounded healthcare chatbot citing public-health sources (WHO, CDC, NIH, MedlinePlus).
- Enable multi-filter hospital search with transparent demo-vs-verified distinction.
- Enforce Role-Based Access Control (RBAC), admin doctor verification, patient-controlled consent, and persistent token revocation.

## 4. Proposed Solution
A decoupled three-tier architecture:
- **Frontend:** Streamlit multipage SaaS UI (`frontend/app.py` + `15` pages in `frontend/pages/`) with a unified `#2196F3` / `#F7FAFE` design system.
- **Backend:** FastAPI + Uvicorn REST API (`12` route modules, `13` service modules).
- **Database:** MySQL Community Server 8.0.45 (`healthcare_db`, port `3307`, `20` tables, `18` foreign keys).

## 5. System Architecture & Technology Stack
- **Frontend:** Streamlit, Plotly, Matplotlib, Seaborn.
- **Backend:** FastAPI, Uvicorn, Pydantic.
- **Database:** MySQL 8.0.45 (`mysql-connector-python`), parameterized SQL queries.
- **ML & RAG:** Scikit-learn, Pandas, NumPy, Sentence Transformers (`all-MiniLM-L6-v2`), FAISS.
- **Security:** `bcrypt` password hashing, HMAC-SHA256 Bearer tokens (`AUTH_SECRET_KEY`), MySQL `revoked_tokens`.

## 6. Database Design
`healthcare_db` consists of `20` normalized tables: `users`, `patient_profiles`, `health_records`, `prediction_history`, `disease_information`, `medicine_information`, `health_precautions`, `wellness_guidance`, `hospitals`, `chat_sessions`, `chat_messages`, `ml_experiments`, `ml_experiment_metrics`, `ml_experiment_parameters`, `doctor_profiles`, `doctor_patient_assignments`, `consultation_notes`, `audit_logs`, `ml_governance_decisions`, and `revoked_tokens`.

## 7. Machine Learning Models
Six production Scikit-Learn pipelines are active in `models/`:
1. Heart Disease (Combined Dataset)
2. Heart Disease (Cleveland Dataset)
3. Diabetes (PIMA)
4. Liver Disease (ILPD)
5. Kidney Disease (CKD)
6. NHANES Cardiometabolic

An isolated **ML Model Comparison & Analytics** sandbox (`experiments/`) supports Stratified Cross-Validation, learning curves, calibration curves, threshold analysis, and experiment logging without modifying production models. All outputs are statistical academic estimates, **not clinical diagnoses**.

## 8. Chatbot RAG Explanation
The AI Healthcare Chatbot embeds curated public-health documents using `all-MiniLM-L6-v2` and indexes them in FAISS. It currently operates in **Retrieval-Only Fallback Mode** (no external LLM API key configured), returning relevant source passages, clickable citations, prompt-injection safeguards, and mandatory medical disclaimers.

## 9. Doctor & Admin Functionality
- **Doctor Portal:** Doctors register with medical credentials (`pending` status), require Admin approval before accessing clinical features, submit patient assignment requests, view records **only** when `consent_status='approved'`, and author consultation notes.
- **Admin Portal:** Administrators manage user activation, doctor verification (`approve`/`reject`/`suspend`), hospital listings, chatbot KB re-ingestion, ML governance decisions, and filterable audit logs (without unrestricted access to patient clinical records).

## 10. Security & Privacy
- Public registration strictly assigns `role='patient'`.
- `authorize_patient_clinical_access` protects `/api/health/records/{user_id}` and `/api/prediction/history/{user_id}`.
- Logout persists token `jti` + `expires_at` in MySQL `revoked_tokens` (verified across Uvicorn restarts, fail-closed on DB error).

## 11. Testing Results
- **6 E2E Suites (`task-2524`):** `50/50` checkpoints passed (`exit=0`).
- **Streamlit `AppTest`:** `16/16` pages passed (`0` exceptions).
- **Playwright Browser QA (Edge Chromium):** `16/16` pages visited, `0` horizontal overflows across Desktop (`1440×900`), Laptop (`1366×768`), Tablet (`768×1024`), and Mobile (`390×844`), `11` screenshots saved (`documentation/browser_test_screenshots/`).
- **8-Class Blood Cell Candidate (`experiments/user_projects/blood_cell_classification/`):** `MLPClassifier` selected via validation macro F1 (`0.9074`) achieved `90.75%` untouched test accuracy (`n=2,562`, macro F1 `0.8983`).
- **Database Integrity:** `0` orphan rows; `7/7` original MySQL user accounts preserved; `.gitignore` excludes `.env` and `DEMO_CREDENTIALS.local.md`.

## 12. Limitations & Future Scope
- **Limitations:** Retrieval-only chatbot fallback without an external LLM key; seeded hospital records are `DEMO DATA (UNVERIFIED)`; fixed-TTL tokens without refresh rotation; academic-only ML models (not clinically validated).
- **Future Scope:** Live hospital API integration with verified coordinates, optional HIPAA/DISHA-compliant deployment hardening, refresh-token rotation, and clinician-verified dataset expansion.
