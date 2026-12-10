# MediAssist AI – 5-to-10 Minute College Demonstration Guide

## Pre-Demo Startup
```powershell
cd D:\python_ml_project
.\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
.\venv\Scripts\python.exe -m streamlit run frontend\app.py --server.port 8501
```
Open `http://127.0.0.1:8501`.

## Suggested 7-Minute Demo Sequence
1. **Minute 1 – System Overview & Design System (`frontend/app.py`):**
   - Point out live backend/ML status badge, current date, KPI cards, and clean healthcare UI (`#2196F3` / `#F7FAFE`).
2. **Minute 2 – Patient Registration, Health Intake & Disease Prediction:**
   - Sign in as a patient, submit a health record, and run a validated ML screening (e.g., Diabetes PIMA or Heart Disease) to show live probability & risk interpretation.
3. **Minute 3 – Patient Dashboard & Plotly Trends (`pages/dashboard.py`):**
   - Show profile completion status, prediction distribution/timeline charts, and health-record trend chart.
4. **Minute 4 – AI Healthcare Chatbot (`pages/ai_chatbot.py`):**
   - Ask a clinical question, highlight FAISS source references, retrieval-only transparency, and medical disclaimer.
5. **Minute 5 – ML Model Comparison & Smart Hospital Finder:**
   - Show `pages/ml_comparison.py` (experiment metrics & separation from production models) and `pages/hospitals.py` (specialty/city filters & demo vs verified distinction).
6. **Minute 6 – Doctor-Patient Consent & Admin Governance:**
   - Show Doctor Portal (`pages/doctor_portal.py`), patient consent approval/revocation (`pages/patient_doctor_requests.py`), and Admin Portal (`pages/admin_portal.py` audit logs & doctor approval).
7. **Minute 7 – Security Hardening Highlights:**
   - Summarize Bearer auth on all clinical/prediction routes, fail-closed MySQL `revoked_tokens` surviving backend restarts, and all 6 passing E2E suites.
