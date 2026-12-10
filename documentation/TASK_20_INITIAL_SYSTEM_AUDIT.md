# Task 20 – Initial System Audit

**Project:** MediAssist AI (`D:\python_ml_project`)  
**Audit Date:** 2026-12-07

---

## 1. Existing Architecture & Module Inventory

- **Backend:** FastAPI (`backend/main.py`) on `http://127.0.0.1:8000` with `16` routers, `88` OpenAPI paths, `94` HTTP operations, `/api/health` (`200`), and `/api/docs` (`200`).
- **Frontend:** Streamlit (`frontend/app.py` + `18` pages in `frontend/pages/`, `19` files total) on `http://127.0.0.1:8501`.
- **Database:** MySQL Community Server (`healthcare_db`, port `3307`), `20` tables, `18` foreign keys.
- **Production ML (`models/`):** `6` active scikit-learn pipelines (`diabetes_pima`, `heart_disease`, `heart_disease_cleveland`, `kidney_disease`, `liver_disease`, `nhanes_cardiometabolic`); `2` pending (`obesity_classification`, `blood_cell_cancer`).
- **Experimental ML/DL (`experiments/user_projects/`):**
  - Blood Cell MLP Baseline (`blood_cell_classification`: test acc `90.75%`, macro F1 `0.8983`)
  - Task 15 PyTorch DNN (`dnn_disease_prediction`)
  - Task 17 SHAP & LIME XAI (`explainable_ai`)
  - Task 18 PubMedBERT Transformer NLP (`transformer_healthcare_nlp`)
  - Task 19 Blood Cell CNN, ResNet18, EfficientNet-B0 & Grad-CAM (`advanced_blood_cell_classification`)
- **Offline Rule-Based Medical NLP:** Task 16 (`backend/services/medical_nlp_service.py`, `frontend/pages/medical_nlp.py`).
- **RAG Chatbot:** FAISS (`data/chatbot_vectorstore`) + `sentence-transformers/all-MiniLM-L6-v2`, automatic `retrieval_fallback` when `GEMINI_API_KEY` is unset.

---

## 2. Known Issues, Gaps & External Blockers Observed at Audit

1. **External Blocker — Live Gemini API:** `GEMINI_API_KEY` is unset (`GEMINI_KEY_SET: False`); chatbot operates in `retrieval_fallback` mode.
2. **External Blocker — Obesity Classification:** `ObesityDataSet_raw_and_data_sinthetic.csv` is not present locally (`pending` in `models/model_registry.json`).
3. **Hardware Constraint:** CPU-only environment (`cuda: False`); GPU execution is `NOT TESTED`.
4. **Security & Route Integrity:** All sensitive routes require JWT Bearer tokens; `0` duplicate OpenAPI routes observed.
