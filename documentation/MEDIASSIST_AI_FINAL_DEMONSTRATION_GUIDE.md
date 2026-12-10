# MediAssist AI 2.0 – Final Demonstration Guide

**Project Location:** `D:\python_ml_project`  
**Demo Accounts Reference:** `DEMO_CREDENTIALS.local.md` *(keep credentials private)*

---

## 1. Reliable Startup & Health Check Procedure

1. Verify MySQL Community Server is running on port `3307` (`healthcare_db`).
2. Start FastAPI Backend:
   ```powershell
   .\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
   ```
3. Start Streamlit Frontend:
   ```powershell
   .\venv\Scripts\python.exe -m streamlit run frontend\app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true
   ```
4. Confirm health endpoints: `http://127.0.0.1:8000/api/health` (`200`), `http://127.0.0.1:8000/api/docs` (`200`), `http://127.0.0.1:8501` (`200`).

---

## 2. Complete Demonstration Sequence

1. **Patient Core Flow (`aarav.sharma.demo@example.com`):** Login → Home Dashboard → Patient Profile (`dashboard.py`) → Health Information → Disease Prediction (Heart/Diabetes/Liver/Kidney/NHANES) → Smart Hospital Finder (`"New York"`).
2. **RAG Chatbot:** Open **AI Healthcare Chatbot**, ask `"What is diabetes?"` → demonstrates FAISS + `all-MiniLM-L6-v2` grounded retrieval (`retrieval_fallback` when `GEMINI_API_KEY` is unset).
3. **Blood Cell Classification & Grad-CAM:** Open **Blood Cell CNN & Grad-CAM**, upload `data/user_ml_projects/datasets/blood_cell_images/eosinophil/EO_483703.jpg`, compare **MLP Baseline** (`90.75%` overall benchmark) vs **ResNet18** (`85.71%` DL candidate), click **Generate Grad-CAM** to show original/heatmap/overlay.
4. **DNN Experiments & XAI (SHAP & LIME):** Open **ML Model Comparison** → **Deep Neural Network Experiments** (PyTorch ANN vs baselines) and **Explainable AI (SHAP & LIME)** (local waterfall, LIME surrogate, global importance).
5. **Medical NLP & PubMedBERT:** Open **Medical NLP Analyzer** (scoped negation/resolved/family-history) and **Transformer NLP (PubMedBERT)** (BC5CDR BIO NER highlighting + Task 16 comparison).
6. **Doctor & Admin Governance:** Login as Doctor (`neha.kulkarni.demo@example.com`) → **Doctor Portal** (consented patient records & consultation notes). Login as Admin (`admin.demo@example.com`) → **Admin Portal** (user management, doctor verification, hospitals, chatbot KB, ML governance, audit log CSV export).

---

## 3. Known Limitations

- Academic research prototype only; **not** clinically validated and **not** a medical diagnostic system.
- Live Gemini generation is `BLOCKED` without `GEMINI_API_KEY` (`retrieval_fallback` active).
- Obesity Level Classification is `BLOCKED` without `ObesityDataSet_raw_and_data_sinthetic.csv`.
- CPU-only environment (`cuda: False`).
