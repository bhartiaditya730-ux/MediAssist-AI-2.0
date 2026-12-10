# MediAssist AI – User Guide

## 1. Patient Workflow
1. **Register / Sign In:** Open **Register** (`pages/register.py`) to create a patient account or **Login** (`pages/login.py`) to sign in.
2. **Home & Patient Dashboard:** View personalized greeting, current date, profile completion status, health records count, prediction count, active doctor connections, and Plotly trend charts (`frontend/app.py`, `pages/dashboard.py`).
3. **Health Information:** Submit symptoms, severity, medical history, and lifestyle details (`pages/health_information.py`).
4. **Disease Prediction:** Run validated ML screening models (Heart Disease, Cleveland Heart, Diabetes PIMA, Liver ILPD, Kidney CKD, NHANES Cardiometabolic) (`pages/disease_prediction.py`).
5. **AI Healthcare Chatbot:** Ask health/prediction questions backed by FAISS RAG retrieval and medical disclaimers (`pages/ai_chatbot.py`).
6. **My Doctor Requests & Consent:** Approve, reject, or revoke doctor access to your clinical records (`pages/patient_doctor_requests.py`).
7. **Smart Hospital Finder & Care Info:** Search hospitals (`pages/hospitals.py`), medicines (`pages/medicine_information.py`), precautions (`pages/precautions.py`), and wellness guidance (`pages/wellness.py`).

## 2. Doctor Workflow
1. **Register:** Submit medical credentials on **Doctor Portal** (`pages/doctor_portal.py`). Status starts as `pending`.
2. **Admin Approval:** Once approved by an Administrator, request patient assignments, inspect records of consented patients, and record consultation notes.

## 3. Administrator Workflow
1. **Bootstrap & Login:** Provision an admin account using `scripts/bootstrap_admin.py` and sign in via **Login**.
2. **Governance (`pages/admin_portal.py`):** Manage user activation, approve/reject/suspend doctors, curate hospital listings, manage chatbot KB + FAISS re-ingestion, review ML governance candidates, and inspect audit logs.
