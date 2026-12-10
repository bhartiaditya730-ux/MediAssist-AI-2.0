# MediAssist AI – 75 Viva Questions & Answers (`TASK_12_VIVA_75_QUESTIONS_ANSWERS.md`)

## Part 1: Project & Architecture (Q1–Q20)
1. **What is MediAssist AI?** An academic healthcare decision-support system combining ML disease screening, RAG chatbot, hospital finder, and Doctor/Admin portals.
2. **Who are the target users?** Patients, verified Doctors, and System Administrators.
3. **Why use a decoupled Frontend and Backend?** Keeps UI (Streamlit) separate from business logic, ML inference, and security enforcement (FastAPI).
4. **What is Streamlit?** A Python framework that turns Python scripts into interactive multipage web dashboards (`frontend/app.py` + `15` subpages).
5. **What is FastAPI?** A modern, fast Python REST API framework with automatic Pydantic validation and Swagger docs (`/api/docs`).
6. **What is Uvicorn?** The ASGI web server running FastAPI on port `8000`.
7. **How do Streamlit and FastAPI communicate?** Via `frontend/components/api_client.py` using HTTP requests with `Authorization: Bearer <token>`.
8. **Why use `api_client.py` instead of calling `requests` in every page?** Centralizes base URL, Bearer header attachment, error parsing, and `401` session-expiration handling.
9. **How is visual consistency maintained?** Via `frontend/components/style.py` (`#2196F3` primary blue, `#F7FAFE` background, Inter/Poppins fonts, `.hc-card`).
10. **What is `safe_page_link()`?** A helper in `sidebar.py` that renders `st.page_link` in multipage runs and falls back cleanly in isolated `AppTest`.
11. **What is the Smart Hospital Finder?** A multi-filter directory (`hospitals.py`) supporting city, area, PIN, specialty, emergency flag, and Haversine distance when coordinates exist.
12. **Why label sample hospitals `DEMO DATA (UNVERIFIED)`?** To avoid presenting academic seed data as verified clinical providers.
13. **How does the Doctor Portal work?** Doctors register (`pending`), get approved by Admin, request patient consent, and view records/write notes only for consented patients.
14. **How does the Admin Portal work?** Admins manage users, approve/reject/suspend doctors, curate hospitals, re-ingest chatbot KB, review ML experiments, and filter audit logs.
15. **Can an Admin read patient health records?** No, `authorize_patient_clinical_access` blocks Admins (`403 Forbidden`) to protect patient privacy.
16. **What is `seed_demo_data.py`?** An idempotent script creating fictional Pune demo accounts (`*.demo@example.com`) through real API workflows.
17. **What happens if `seed_demo_data.py` runs twice?** Zero duplicate records are created.
18. **Why keep `experiments/` separate from `models/`?** Experimental comparisons and user uploads never overwrite production disease prediction models.
19. **What is `requirements.txt`?** Lists all Python dependencies for reproducible virtual environment setup.
20. **Does MediAssist AI replace a doctor?** No; it is strictly an educational academic prototype with mandatory medical disclaimers.

## Part 2: Machine Learning (Q21–Q40)
21. **Which 6 production disease models are deployed?** Heart Combined, Heart Cleveland, PIMA Diabetes, ILPD Liver, CKD Kidney, NHANES Cardiometabolic.
22. **What is Logistic Regression?** A linear classifier using the sigmoid function to estimate class probabilities.
23. **What is a Decision Tree?** A tree of feature threshold splits minimizing Gini impurity or entropy.
24. **What is Random Forest?** An ensemble of Decision Trees trained on bootstrap samples (bagging) to reduce overfitting.
25. **What is Extra Trees?** Extremely Randomized Trees that select split cut-points randomly for speed and variance reduction.
26. **What is SVM (RBF)?** Support Vector Machine with Radial Basis Function kernel finding a maximum-margin nonlinear boundary.
27. **What is KNN?** K-Nearest Neighbors classifying by majority vote of the `k` closest scaled training samples.
28. **What is Gradient Boosting?** Sequentially trains trees to correct residual errors of prior trees.
29. **What is an MLP Classifier?** A Multi-Layer Perceptron neural network with hidden layers `(256, 128)` trained via backpropagation.
30. **What is a Scikit-learn `Pipeline`?** Chains preprocessing (`SimpleImputer`, `StandardScaler`) and estimator so fit statistics never leak from test data.
31. **What is Data Leakage?** When test-set statistics (e.g., scaling or median imputation before splitting) influence training, inflating metrics.
32. **How did you fix PIMA's zero-coded missing values?** Masked `0`s in `Glucose`, `BloodPressure`, `SkinThickness`, `Insulin`, and `BMI` to `NaN` and imputed inside training folds.
33. **What is Stratified Train/Test Split?** Splits data while preserving exact class percentages in train, validation, and test sets.
34. **What is Cross-Validation?** Splitting training data into `k` folds to measure average performance and variance before touching the test set.
35. **Why is Accuracy misleading on imbalanced data?** Predicting the majority class can give high accuracy while missing positive patients.
36. **Define Precision and Recall.** Precision = `TP/(TP+FP)`; Recall = `TP/(TP+FN)` (critical to avoid missing sick patients).
37. **What is F1-score?** Harmonic mean of Precision and Recall (`2*P*R/(P+R)`).
38. **What is ROC-AUC?** Area under the True Positive Rate vs False Positive Rate curve across thresholds.
39. **How was the 8-class Blood Cell model trained?** Extracted 278-dim RGB/HSV/spatial/gradient features from `64×64` images, selected `MLPClassifier` via validation macro F1 (`0.9074`), and achieved `90.75%` untouched test accuracy.
40. **Why not claim 99.58% on Blood Cell Classification?** The notebook's 99.58% used high-res Kaggle images + EfficientNetB3; our local compressed dataset (`63×64`/`64×64`) was independently evaluated at `90.75%`.

## Part 3: Database & Backend (Q41–Q55)
41. **Which database engine and port are used?** MySQL Community Server 8.0.45 (`healthcare_db`, port `3307`).
42. **How many tables and foreign keys exist?** `20` tables and `18` foreign keys.
43. **What does `users` store?** `user_id`, `name`, `email`, `password_hash`, `role`, `is_active`, timestamps.
44. **What does `health_records` store?** Patient age, gender, symptoms, severity, duration, medical history, medications, lifestyle fields.
45. **What does `prediction_history` store?** User ID, predicted disease, probability, model version, and timestamp.
46. **How is doctor verification stored?** In `doctor_profiles.verification_status` (`pending`, `approved`, `rejected`, `suspended`).
47. **How is patient consent tracked?** In `doctor_patient_assignments` (`assignment_status`, `consent_status`).
48. **What does `consultation_notes` store?** Doctor-authored clinical observations, notes, and follow-up linked to `patient_id` and `doctor_id`.
49. **What does `audit_logs` store?** Actor ID, role, action, target resource, status, and timestamp (with sensitive fields redacted).
50. **What does `revoked_tokens` store?** `jti` (PK), `expires_at` (indexed), and `revoked_at`.
51. **Why index `expires_at` in `revoked_tokens`?** Speeds up purging expired revocation rows on logout.
52. **What is `database/migrate_rbac_portals.py`?** An idempotent migration script safely adding RBAC/portal/revocation tables and columns without dropping data.
53. **How does `backend/database.py` prevent SQL injection?** Uses parameterized `%s` placeholders with `mysql-connector-python` connection pooling.
54. **What is Pydantic?** Data validation library used by FastAPI to enforce field types, ranges, and `422` errors.
55. **How are files organized in `backend/`?** Modular `routes/` (HTTP layer) delegating to `services/` (business logic).

## Part 4: AI Chatbot & RAG (Q56–Q65)
56. **What is RAG?** Retrieval-Augmented Generation: retrieving relevant trusted passages before generating an answer.
57. **Why use RAG instead of a plain LLM?** Reduces hallucinations and grounds answers in WHO/CDC/NIH/MedlinePlus documents with citations.
58. **What model creates embeddings?** SentenceTransformer `all-MiniLM-L6-v2` cached via `@lru_cache(maxsize=1)`.
59. **What is FAISS?** Vector similarity index (`index.faiss`) searching top-`k` (`top_k=3`, `min_score=0.25`) chunks.
60. **What happens if `GEMINI_API_KEY` is not set?** Chatbot runs transparently in **Retrieval-Only Fallback Mode**.
61. **How is Gemini called when configured?** Via `google-genai` `Client(api_key=...).interactions.create(model="gemini-4-hydrogen", ..., store=False)`.
62. **Why pass `store=False`?** Prevents external storage of user healthcare queries on the API provider side.
63. **How are prompt injections blocked?** `safety_service.py` filters override phrases before retrieval, and `rag_service.py` sanitizes retrieved chunks.
64. **How are emergency symptoms handled?** Terms like `chest pain` or `difficulty breathing` trigger immediate urgent-care redirection.
65. **How can the chatbot explain a user's prediction?** `_detect_prediction_intent` queries `prediction_history` strictly `WHERE user_id = %s` for the authenticated user only.

## Part 5: Security & Testing (Q66–Q75)
66. **How are passwords hashed?** With salted `bcrypt` (`backend/services/auth.py`).
67. **What is inside the Bearer token?** Base64url JSON (`sub`, `role`, `jti`, `iat`, `exp`) signed with HMAC-SHA256 (`AUTH_SECRET_KEY`).
68. **What happens on logout?** `POST /api/users/logout` inserts the token `jti` into MySQL `revoked_tokens`, invalidating it even after backend restarts.
69. **What happens if the database fails during token verification?** Fail-closed: `decode_access_token` returns `None` -> `401 Unauthorized`.
70. **Can a patient register as an admin?** No; public `/api/users/register` always sets `role='patient'`.
71. **How is Blood Cell ZIP upload secured?** Rejects `..` path traversal, executables, corrupt/oversized archives (`>50 MB` / `>150 MB` uncompressed), and isolates per `user_{id}`.
72. **What is Streamlit `AppTest`?** Official headless UI testing framework verifying all `16` pages load with `0` exceptions.
73. **What did Playwright browser testing verify?** All `16` pages visited in Edge Chromium with `0` horizontal overflows across `1440×900`, `1366×768`, `768×1024`, and `390×844`.
74. **How many E2E suites exist?** Six suites (`test_security_hardening_e2e.py`, `test_doctor_admin_portals_e2e.py`, `test_smart_hospital_finder_e2e.py`, `test_ml_comparison_e2e.py`, `test_chatbot_e2e.py`, `test_new_lifecycle_e2e.py`) totaling `50/50` checkpoints.
75. **Were the 7 original MySQL user accounts preserved?** Yes, `7/7` original user accounts remain intact with unchanged password hashes.
