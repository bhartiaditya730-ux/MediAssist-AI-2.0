# MediAssist AI – Project Module Explanation (`PROJECT_MODULE_EXPLANATION.md`)

1. **User Authentication & Patient Dashboard (`backend/routes/users.py`, `health.py`, `frontend/app.py`, `pages/dashboard.py`):**
   - `bcrypt` password hashing, HMAC-SHA256 Bearer tokens (`AUTH_SECRET_KEY`), MySQL `revoked_tokens` on logout, patient profile completion %, health-record & screening history, and Plotly trends.
2. **Six Production Disease Prediction Pipelines (`backend/routes/prediction.py`, `backend/services/prediction_service.py`, `models/`):**
   - Isolated Scikit-learn pipelines for `heart_disease`, `heart_disease_cleveland`, `diabetes_pima`, `liver_disease`, `kidney_disease`, and `nhanes_cardiometabolic` with Pydantic input bounds & MySQL prediction history.
3. **AI Healthcare Chatbot with RAG & Gemini (`backend/routes/chatbot.py`, `chatbot_service.py`, `rag_service.py`, `embedding_service.py`, `safety_service.py`, `chat_storage.py`):**
   - `all-MiniLM-L6-v2` + FAISS retrieval, `google-genai` (`gemini-4-hydrogen`, `store=False`) when `GEMINI_API_KEY` is configured, automatic **Retrieval-Only Fallback Mode** when unset/unavailable, emergency/prompt-injection guardrails, and user-scoped prediction explanation.
4. **Advanced ML Model Comparison & Dynamic Dataset Upload (`backend/routes/ml_comparison.py`, `ml_comparison_service.py`, `frontend/pages/ml_comparison.py`):**
   - Stratified CV, learning/calibration/threshold curves, 6 core algorithms, custom binary CSV upload (`experiments/uploaded_datasets/`), and MySQL experiment tracking.
5. **8-Class Blood Cell Image Classification (`backend/services/blood_cell_inference_service.py`, `user_ml_projects_service.py`, `scripts/train_blood_cell_8class.py`):**
   - Isolated candidate `mlp_classifier` trained on `17,075` unique `64×64` RGB images (`90.75%` untouched test accuracy) under `experiments/user_projects/blood_cell_classification/`.
6. **Smart Hospital Finder (`backend/routes/hospitals.py`, `hospital_service.py`, `frontend/pages/hospitals.py`):**
   - Multi-filter search (`name`, `city`, `area`, `pin_code`, `specialty`, `emergency_services`, `verification_status`), disease-to-specialty guide, `DEMO DATA (UNVERIFIED)` labels, and coordinate-gated Haversine distance.
7. **Doctor & Admin Portals (`backend/routes/doctor.py`, `consent.py`, `admin.py`, `frontend/pages/doctor_portal.py`, `patient_doctor_requests.py`, `admin_portal.py`):**
   - Admin doctor verification (`pending` -> `approved`/`rejected`/`suspended`), patient-controlled assignment consent & revocation, doctor-authored consultations, and admin governance + filterable audit logs.
