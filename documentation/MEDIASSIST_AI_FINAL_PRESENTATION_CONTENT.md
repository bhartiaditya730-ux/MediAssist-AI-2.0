# MediAssist AI – Final Presentation Content (17-Slide Deck)

## Slide 1: Title
**MediAssist AI – AI-Based Healthcare Assistance and Disease Prediction System**  
Second-Year BTech (AIML) Academic Project Demonstration

## Slide 2: Introduction
MediAssist AI is an integrated, role-secured healthcare decision-support platform combining multi-disease machine learning screening, a retrieval-augmented health assistant, a smart hospital directory, and consent-based Patient, Doctor, and Admin portals.

## Slide 3: Problem Statement
Patients face fragmented health tools—separate symptom trackers, unverified medical search results, and no unified way to run preliminary risk screenings or selectively share records with verified clinicians.

## Slide 4: Objectives
1. Deliver 6 validated Scikit-learn disease screening pipelines with strict input bounds.
2. Provide a retrieval-grounded AI healthcare assistant citing WHO/CDC/NIH/MedlinePlus.
3. Support isolated ML model comparison, custom CSV upload, and 8-class blood-cell classification.
4. Enforce RBAC (`patient`, `doctor`, `admin`), admin doctor verification, and patient consent.

## Slide 5: Existing System vs. Proposed System
- **Existing:** Isolated calculators, ungrounded chatbots, no consent-based clinical record sharing.
- **Proposed:** Unified FastAPI + Streamlit + MySQL 8.0.45 platform with leakage-free ML pipelines, FAISS RAG, RBAC, and persistent token revocation.

## Slide 6: System Architecture
`User → Streamlit Frontend (16 pages) → FastAPI Backend (12 routers) → RBAC & Revocation (MySQL revoked_tokens) → 13 Services → MySQL (20 tables) / ML Pipelines (models/) / FAISS Vectorstore`

## Slide 7: Technology Stack
- **Frontend:** Streamlit, Plotly, Matplotlib, Seaborn
- **Backend:** FastAPI, Uvicorn, Pydantic
- **Database:** MySQL 8.0.45 (`healthcare_db`, port `3307`)
- **ML & RAG:** Scikit-learn, Pandas, NumPy, Sentence Transformers (`all-MiniLM-L6-v2`), FAISS, `google-genai`
- **Security:** `bcrypt`, HMAC-SHA256 Bearer tokens, MySQL `revoked_tokens`

## Slide 8: Database Design
`20` normalized tables and `18` foreign keys (`users`, `health_records`, `prediction_history`, `doctor_profiles`, `doctor_patient_assignments`, `consultation_notes`, `chat_sessions`, `chat_messages`, `ml_experiments`, `ml_governance_decisions`, `hospitals`, `audit_logs`, `revoked_tokens`, plus reference tables).

## Slide 9: ML Model Methodology
- All preprocessing (`SimpleImputer`, `StandardScaler`, `OneHotEncoder`) is fitted strictly inside Scikit-learn `Pipeline` training folds to eliminate data leakage.
- Evaluation uses Stratified K-Fold CV, Accuracy, Precision, Recall, F1-score, ROC-AUC, and Confusion Matrices.
- Experimental runs (`experiments/`) are strictly isolated from production (`models/`).

## Slide 10: Blood Cell Image Classification
- `17,075` unique `63×64`/`64×64` RGB images across all `8` classes (`basophil`, `eosinophil`, `erythroblast`, `ig`, `lymphocyte`, `monocyte`, `neutrophil`, `platelet`), deduplicated by SHA-256 (`17` duplicates removed) and split `70/15/15` (`11,952 / 2,561 / 2,562`).
- `MLPClassifier` (selected via validation macro F1 `0.9074`) achieved **`90.75%` untouched test accuracy** (macro F1 `0.8983`). Academic research prototype only.

## Slide 11: AI Chatbot & RAG
- Embeds public-health documents with `all-MiniLM-L6-v2` into FAISS (`data/chatbot_vectorstore/`).
- Supports `google-genai` (`gemini-4-hydrogen`, `store=False`) when `GEMINI_API_KEY` is configured, and operates transparently in **Retrieval-Only Fallback Mode** when unset, with prompt-injection and emergency triage guardrails.

## Slide 12: Doctor & Admin Portals
- **Doctor Portal:** Admin verification required (`pending` → `approved`), patient consent required (`consent_status='approved'`), consultation note authoring.
- **Admin Portal:** User activation, doctor verification, hospital curation, chatbot KB re-ingestion, ML governance, and filterable/exportable audit logs (clinical records denied to admins).

## Slide 13: Results & Evaluation
- **6 Production Models:** Active (`70.18%`–`97.50%` test accuracy across Heart, Cleveland, Diabetes, Liver, CKD, NHANES).
- **Blood Cell Candidate:** `90.75%` untouched test accuracy across 8 classes.
- **Testing:** `50/50` E2E checkpoints, `16/16` Streamlit `AppTest` pages, `16/16` Playwright pages (`0` overflows).

## Slide 14: Security
- `bcrypt` password hashing, HMAC-SHA256 Bearer tokens, MySQL `revoked_tokens` surviving backend restarts, parameterized SQL queries, IDOR protection, and `authorize_patient_clinical_access`.

## Slide 15: Limitations
- Chatbot operates in Retrieval-Only Fallback Mode without a live `GEMINI_API_KEY`.
- Obesity Level Classification dataset CSV (`ObesityDataSet_raw_and_data_sinthetic.csv`) is pending user upload.
- Hospital demo listings are `DEMO DATA (UNVERIFIED)`; ML models are academic screening tools, not clinically validated.

## Slide 16: Future Scope
- Clinically validated multi-center datasets, verified hospital directory APIs, refresh-token rotation, and GPU-accelerated deep CNNs in WSL2/Linux.

## Slide 17: Conclusion
MediAssist AI demonstrates a secure, modular, and thoroughly tested full-stack AIML healthcare decision-support platform suitable for academic demonstration.
