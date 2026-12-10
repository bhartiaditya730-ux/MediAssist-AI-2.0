# MediAssist AI – Live Demonstration Script

**Project Location:** `D:\python_ml_project`  
**Demo Accounts Reference:** `DEMO_CREDENTIALS.local.md` *(do not expose credentials publicly)*

---

## 1. Exact Startup Commands

Ensure MySQL is running on port `3307` (`healthcare_db`), then open two terminals in `D:\python_ml_project`:

**Terminal 1 – FastAPI Backend (`127.0.0.1:8000`):**
```powershell
.\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2 – Streamlit Frontend (`127.0.0.1:8501`):**
```powershell
.\venv\Scripts\python.exe -m streamlit run frontend\app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true
```

Verify services:
- Backend API Docs: `http://127.0.0.1:8000/api/docs`
- Frontend UI: `http://127.0.0.1:8501`

---

## 2. Step-by-Step Live Demo Sequence

### Part A – Patient Journey (`aarav.sharma.demo@example.com`)
1. **Home & Login:** Open `http://127.0.0.1:8501`, navigate to **Login**, and sign in with the demo patient account.
2. **Patient Profile & Dashboard:** Open **Patient Profile** (`dashboard.py`) to show KPI cards, tabs (`Patient Profile`, `Health Information`, `Prediction History & Analytics`, `My Doctors & Consultations`), interactive Plotly charts, and CSV export.
3. **Health Intake:** Open **Health Information**, enter symptoms/lifestyle factors, click **Save Health Information** → verify confirmation banner.
4. **Disease Prediction:** Open **Disease Prediction**, run **Heart Disease Screening** (or Diabetes/Liver/Kidney) → show risk probability card and explain educational decision-support disclaimer.
5. **AI Healthcare Chatbot:** Open **AI Healthcare Chatbot**, ask `"What is diabetes?"` → show grounded RAG retrieval response (`retrieval_fallback` mode when `GEMINI_API_KEY` is unset).
6. **8-Class Blood Cell Classification:** Open **ML Model Comparison → My Trained ML Projects**, upload a sample cell image (e.g., `data/user_ml_projects/datasets/blood_cell_images/eosinophil/EO_483703.jpg`), click **Predict Blood Cell Class** → show predicted class and 8-class probability breakdown.
7. **Smart Hospital Finder:** Open **Smart Hospital Finder**, search `"New York"` → show filtered hospital cards.
8. **Persistence Check & Logout:** Refresh or revisit **Patient Profile**, confirm newly saved health/prediction records appear, then click **Logout**.

### Part B – Doctor Journey (`neha.kulkarni.demo@example.com`)
1. Sign in with the demo doctor account and open **Doctor Portal**.
2. Show **Assigned Patients** (consent-gated access to patient health records and AI screening history).
3. Open **Consultations**, record a new **Consultation Note**, click **Save Consultation Note**, and verify it appears under Previous Consultation Notes.
4. Click **Logout**.

### Part C – Administrator Journey (`admin.demo@example.com`)
1. Sign in with the demo admin account and open **Admin Portal**.
2. Show top KPI cards and **Users** tab (search and role filter).
3. Open **Doctor Verification** tab to demonstrate pending doctor approval/rejection controls.
4. Show **Hospitals**, **Chatbot Knowledge**, and **ML Governance** tabs.
5. Open **Audit Logs**, apply a filter, and click **Export Filtered Audit Logs (CSV)** to download `audit_logs_filtered.csv`.
6. Click **Logout**.

---

## 3. Expected Outcomes & Known Limitations

- **Expected Outcomes:** All 16 Streamlit pages load without exceptions; 6 tabular production models and the isolated 8-class Blood Cell classifier return calibrated probabilities; MySQL persists all records across sessions with `0` foreign-key orphans.
- **Known Limitations:**
  - **Educational Decision-Support Only:** MediAssist AI models are trained on public benchmark datasets and are not clinically certified diagnostic devices.
  - **Live Gemini Generation (`BLOCKED` without key):** If `GEMINI_API_KEY` is unset in `.env`, the chatbot automatically operates in `retrieval_fallback` mode using the local FAISS vectorstore (`data/chatbot_vectorstore`).
  - **Obesity Level Classification (`BLOCKED`):** Requires `ObesityDataSet_raw_and_data_sinthetic.csv` to be supplied before training/enabling.
