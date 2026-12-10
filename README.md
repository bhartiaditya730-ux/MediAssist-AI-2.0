# MediAssist AI 2.0

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white)](https://www.mysql.com/)
[![PyTorch](https://img.shields.io/badge/PyTorch-Deep%20Learning-EE4C2C?logo=pytorch&logoColor=white)](https://pytorch.org/)
[![Gemini](https://img.shields.io/badge/Gemini%202.5%20Flash-RAG%20Chatbot-4285F4?logo=google&logoColor=white)](https://ai.google.dev/)

**MediAssist AI 2.0** is an end-to-end, role-based healthcare assistance and predictive analytics platform combining **scikit-learn disease screening pipelines**, **PyTorch deep learning & blood-cell computer vision (CNN, ResNet18, EfficientNet-B0 + Grad-CAM)**, **PubMedBERT biomedical NLP**, **SHAP & LIME explainable AI**, and a **Gemini 2.5 Flash + FAISS RAG educational assistant**, backed by **FastAPI**, **Streamlit**, and **MySQL 8.0**.

> **Medical Disclaimer:** MediAssist AI 2.0 is an academic and educational software engineering project. All ML/DL predictions, blood-cell classifications, NLP extractions, and chatbot responses are **screening/educational estimates only** — they are not clinically validated, not FDA/CE approved, and must never be used for medical diagnosis or treatment.

---

## Table of Contents
- [Problem Statement & Objectives](#problem-statement--objectives)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Database Architecture](#database-architecture)
- [Technology Stack](#technology-stack)
- [Machine Learning & Deep Learning Models](#machine-learning--deep-learning-models)
- [Healthcare Chatbot & RAG Architecture](#healthcare-chatbot--rag-architecture)
- [Authentication, RBAC & Security](#authentication-rbac--security)
- [Installation & Startup (Windows)](#installation--startup-windows)
- [Testing & Verification Results](#testing--verification-results)
- [Screenshots Gallery](#screenshots-gallery)
- [Project Structure](#project-structure)
- [Known Limitations & Future Scope](#known-limitations--future-scope)
- [License](#license)

---

## Problem Statement & Objectives
Modern clinical decision-support prototypes often suffer from disconnected notebooks, data-leakage-prone preprocessing, unauthenticated endpoints, and opaque black-box predictions. **MediAssist AI 2.0** addresses these gaps by:
1. Packaging leakage-free scikit-learn pipelines behind strict clinical-bounds API validation (`422` on missing/out-of-range inputs).
2. Enforcing **Patient, Doctor, and Admin RBAC**, explicit patient consent grant/revocation, and JWT token revocation.
3. Providing visual and tabular explainability via **SHAP**, **LIME**, and **Grad-CAM**.
4. Grounding conversational health Q&A in **FAISS + Sentence Transformers** retrieval from trusted public health references (WHO, CDC, NIH, MedlinePlus) with **Gemini 2.5 Flash** and automatic retrieval-only fallback.

---

## Key Features
- **6 Active Production Disease Screening Models:** Heart Disease (Combined & Cleveland), PIMA Diabetes, Liver Disease (ILPD), Chronic Kidney Disease, and NHANES Cardiometabolic Risk.
- **ML Model Comparison & PyTorch DNN Sandbox:** Fair stratified cross-validation, Plotly ROC/PR/calibration curves, and MySQL-backed experiment tracking (`experiments/`).
- **Explainable AI (XAI):** Global & local SHAP and LIME explanations for tabular screening models.
- **Blood Cell Image Classification & Grad-CAM:** 8-class microscopy classifier (`mlp_baseline`, `custom_cnn`, `resnet18`, `efficientnet_b0`) with spatial Grad-CAM heatmaps, plus an isolated Task 29 6-class experimental `ResNet18` candidate.
- **Medical NLP & PubMedBERT:** Symptom extraction, negation detection, and PubMedBERT biomedical classification/NER.
- **Gemini 2.5 Flash + FAISS RAG Chatbot:** Live LLM + RAG with safety guardrails, patient prediction explanation, source citations, and automatic retrieval fallback.
- **Patient, Doctor & Admin Portals:** Doctor registration/approval workflow, patient-doctor assignment, consent grant/revocation, consultation notes, hospital finder, and audit logging.

---

## System Architecture

```mermaid
flowchart LR
    UI["Streamlit Multipage Frontend (18 Pages, Light/Dark Theme)"] -->|HTTP + Bearer JWT| API["FastAPI Backend (17 Routers, Rate Limit + Security Headers)"]
    API --> AUTH["RBAC, Consent & Token Revocation"]
    API --> ML["Scikit-Learn Production & Experimental Pipelines"]
    API --> CV["PyTorch Blood Cell CNN / ResNet18 / EfficientNet-B0 + Grad-CAM"]
    API --> NLP["Medical NLP + PubMedBERT + SHAP/LIME"]
    API --> RAG["FAISS + SentenceTransformers (all-MiniLM-L6-v2)"]
    RAG --> LLM["Gemini 2.5 Flash (models.generate_content) + Retrieval Fallback"]
    AUTH --> DB[("MySQL 8.0 (healthcare_db, 20 Tables, 18 FKs)")]
    ML --> DB
    LLM --> DB
```

See [documentation/PROJECT_ARCHITECTURE.md](documentation/PROJECT_ARCHITECTURE.md) and [documentation/API_DOCUMENTATION.md](documentation/API_DOCUMENTATION.md).

---

## Database Architecture

MySQL 8.0 (`healthcare_db`, InnoDB) with **20 tables** and **18 verified foreign keys** (`0` orphan rows).

```mermaid
erDiagram
    users ||--o| patient_profiles : has
    users ||--o| doctor_profiles : has
    users ||--o{ health_records : owns
    users ||--o{ prediction_history : owns
    users ||--o{ chat_sessions : owns
    chat_sessions ||--o{ chat_messages : contains
    doctor_profiles ||--o{ doctor_patient_assignments : assigned
    users ||--o{ doctor_patient_assignments : patient
    doctor_profiles ||--o{ consultation_notes : authors
    users ||--o{ ml_experiments : runs
    ml_experiments ||--o{ ml_experiment_metrics : logs
    ml_experiments ||--o{ ml_governance_decisions : reviewed
```

See [documentation/DATABASE_DOCUMENTATION.md](documentation/DATABASE_DOCUMENTATION.md) and [database/healthcare_database.sql](database/healthcare_database.sql).

---

## Technology Stack
| Layer | Technologies |
|---|---|
| **Backend** | Python 3.12, FastAPI, Uvicorn, Pydantic |
| **Frontend** | Streamlit (Multipage + Custom Light/Dark Design System), Plotly |
| **Database** | MySQL 8.0, `mysql-connector-python`, `bcrypt` |
| **ML & XAI** | `scikit-learn`, `pandas`, `numpy`, `joblib`, `shap`, `lime` |
| **Deep Learning & CV** | `torch`, `torchvision`, `Pillow`, ResNet18, EfficientNet-B0, Custom CNN, Grad-CAM |
| **NLP & RAG** | `transformers` (PubMedBERT), `sentence-transformers` (`all-MiniLM-L6-v2`), `faiss-cpu`, `google-genai` (`gemini-2.5-flash`) |

---

## Machine Learning & Deep Learning Models

### Active Production Screening Models (`models/`)
| Registry Key | Condition | Features | Algorithm | Verified Test Performance |
|---|---|---:|---|---|
| `diabetes_pima` | Diabetes (PIMA) | 8 | Logistic Regression v2.0.0 | Acc `0.7078`, ROC-AUC `0.8130` |
| `kidney_disease` | Chronic Kidney Disease | 13 | SVM (RBF) | Acc `0.9750`, ROC-AUC `0.9973` |
| `heart_disease` | Heart Disease (Combined) | 13 | Scikit-learn Pipeline | Active & verified |
| `heart_disease_cleveland` | Heart Disease (Cleveland) | 13 | Scikit-learn Pipeline | Active & verified |
| `liver_disease` | Liver Disease (ILPD) | 10 | Scikit-learn Pipeline | Active & verified |
| `nhanes_cardiometabolic` | Cardiometabolic Risk | 8 | Scikit-learn Pipeline | Active & verified |

### Blood Cell Classification (8-Class Primary vs 6-Class Experimental)
| Model | Class Scope | Test Accuracy | Macro F1 | Explainability |
|---|---|---:|---:|---|
| `mlp_baseline` | 8 classes | `0.9075` | `0.8983` | Handcrafted 64x64 features |
| `resnet18` | 8 classes | `0.8571` | `0.8333` | Grad-CAM (`layer4[-1]`) |
| `custom_cnn` | 8 classes | `0.8489` | `0.8302` | Grad-CAM (`features[12]`) |
| `efficientnet_b0` | 8 classes | `0.7471` | `0.7015` | Grad-CAM (`features[-1]`) |
| `resnet18_6class` *(Task 29 Exp.)* | 6 classes *(excludes `ig`, `neutrophil`)* | `0.8225` | `0.7918` | Isolated candidate (not promoted) |

> **Note:** Obesity Level Classification (`obesity_classification`) is **`BLOCKED / NOT TESTED`** because `ObesityDataSet_raw_and_data_sinthetic.csv` is not distributed; the endpoint intentionally returns HTTP `503`. Binary weights and datasets are excluded from Git (see [models/README.md](models/README.md) and [data/README.md](data/README.md)).

---

## Healthcare Chatbot & RAG Architecture
- **Vector Store:** FAISS index over `7` curated WHO/CDC/NIH/MedlinePlus documents (`27` chunks) embedded with `all-MiniLM-L6-v2`.
- **LLM Generation:** `gemini-2.5-flash` via `google-genai` (`client.models.generate_content`) with bounded wall-clock timeout (`LLM_TIMEOUT_SECONDS`) and automatic **Retrieval-Only Fallback** if Gemini is unconfigured or temporarily unavailable.
- **Safety & Privacy:** Refuses diagnosis/prescription requests, enforces user session ownership, and explains only the authenticated user's own stored screening results.

---

## Authentication, RBAC & Security
- **JWT + Token Revocation:** Logout immediately persists tokens to MySQL `revoked_tokens`.
- **RBAC & Consent:**
  - Doctors register in `pending` status and require Admin approval.
  - Doctors can access patient clinical records **only** after assignment **and** explicit patient consent; revoking consent blocks access immediately (`403`).
- **Hardening:** Parameterized SQL queries, `CLINICAL_BOUNDS` validation (`422`), security response headers, and process-local rate limiting.

---

## Installation & Startup (Windows)

```powershell
# 1. Clone & install dependencies
git clone https://github.com/bhartiaditya730-ux/MediAssist-AI-2.0.git
cd MediAssist-AI-2.0
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Configure environment
Copy-Item .env.example .env
# Edit .env with MySQL credentials, AUTH_SECRET_KEY, and GEMINI_API_KEY

# 3. Initialize MySQL schema & RAG vectorstore
mysql -h localhost -P 3307 -u root -p < database\healthcare_database.sql
.\venv\Scripts\python.exe database\init_db.py
.\venv\Scripts\python.exe database\migrate_hospitals.py
.\venv\Scripts\python.exe database\migrate_rbac_portals.py
.\venv\Scripts\python.exe scripts\ingest_chatbot_knowledge.py

# 4. Run Backend (Port 8000) & Frontend (Port 8501)
.\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
.\venv\Scripts\python.exe -m streamlit run frontend\app.py --server.address 127.0.0.1 --server.port 8501
```

Full step-by-step instructions: [documentation/INSTALLATION_GUIDE.md](documentation/INSTALLATION_GUIDE.md).

---

## Testing & Verification Results
All core suites were executed against the local codebase and verified:
- **Bytecode Compilation:** `.\venv\Scripts\python.exe -m compileall -q backend frontend scripts` — **PASS**
- **Streamlit AppTests & DB Integrity:** `19/19` pages rendered (`0` failures), `6/6` production models loaded, `18/18` MySQL FKs (`0` orphans) — **PASS**
- **Core Lifecycle E2E (`test_new_lifecycle_e2e.py`):** `15/15` — **PASS**
- **Doctor/Admin RBAC & Security (`test_doctor_admin_portals_e2e.py`, `test_security_hardening_e2e.py`):** `25/25` + `6/6` — **PASS**
- **Advanced Blood Cell 8-Class + Grad-CAM (`test_advanced_blood_cell_e2e.py`):** **PASS**
- **Chatbot & RAG E2E (`test_chatbot_e2e.py`) + 11-Question Live UI Verification:** **PASS**
- **Playwright 4-Viewport Visual QA:** `19/19` screens across desktop, laptop, tablet, and mobile (`0` overflows, `0` broken images, `0` page errors) — **PASS**

---

## Screenshots Gallery

| Login | Patient Dashboard |
|---|---|
| ![Login](screenshots/login.png) | ![Patient Dashboard](screenshots/patient_dashboard.png) |

| Disease Prediction | ML Model Comparison |
|---|---|
| ![Disease Prediction](screenshots/disease_prediction.png) | ![ML Comparison](screenshots/ml_comparison.png) |

| Medical NLP | PubMedBERT Transformer NLP |
|---|---|
| ![Medical NLP](screenshots/medical_nlp.png) | ![PubMedBERT](screenshots/pubmedbert_nlp.png) |

| Blood Cell CNN & Grad-CAM | AI Healthcare Chatbot (RAG) |
|---|---|
| ![Blood Cell Classification](screenshots/blood_cell_classification.png) | ![AI Chatbot](screenshots/ai_chatbot.png) |

| Doctor Portal | Admin Dashboard |
|---|---|
| ![Doctor Portal](screenshots/doctor_portal.png) | ![Admin Dashboard](screenshots/admin_dashboard.png) |

---

## Project Structure
```text
MediAssist-AI-2.0/
├── backend/               # FastAPI routers, services, database pool & RBAC
├── frontend/              # Streamlit multipage UI & shared design system
├── database/              # MySQL 8.0 DDL & migration scripts
├── models/                # Model registry, production & experimental docs
├── data/                  # Dataset documentation (raw CSVs excluded)
├── experiments/           # Isolated ML/CV/NLP experimentation sandbox
├── scripts/               # Training, RAG ingestion & evaluation scripts
├── screenshots/           # Genuine application UI screenshots
├── documentation/         # Architecture, API, DB, ML & audit reports
├── .env.example           # Sanitized environment template
├── .gitignore             # Excludes secrets, dumps, raw data & >100MB weights
├── requirements.txt       # Python dependencies
├── CONTRIBUTING.md        # Contribution & security guidelines
└── LICENSE                # MIT License (Copyright (c) 2026 Aditya Vaibhav Bharti)
```

---

## Known Limitations & Future Scope
- **Limitations:** Not clinically validated; Obesity dataset missing (`503`); large binary checkpoints excluded from Git. See [documentation/KNOWN_LIMITATIONS.md](documentation/KNOWN_LIMITATIONS.md).
- **Future Scope:** External clinical cohort validation, GitHub Releases / Git LFS distribution for pretrained checkpoints, Redis-backed distributed rate limiting, and Obesity dataset integration once acquired.

---

## License
This project's original source code is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details (`Copyright (c) 2026 Aditya Vaibhav Bharti`). Third-party datasets, Python packages, and pretrained weights remain subject to their respective upstream licenses.
