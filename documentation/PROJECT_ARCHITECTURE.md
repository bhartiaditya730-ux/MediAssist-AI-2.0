# Project Architecture — MediAssist AI 2.0

```mermaid
flowchart LR
    UI["Streamlit Multipage Frontend (18 Pages, Light/Dark Theme)"] -->|HTTP + Bearer JWT| API["FastAPI Backend (17 Routers, Rate Limit + Security Headers)"]
    API --> AUTH["RBAC, Consent & Token Revocation"]
    API --> ML["Scikit-Learn Production & Experimental Pipelines"]
    API --> CV["PyTorch Blood Cell CNN / ResNet18 / EfficientNet-B0 + Grad-CAM"]
    API --> NLP["Medical NLP + PubMedBERT Classifier/NER + SHAP/LIME"]
    API --> RAG["FAISS + SentenceTransformers (all-MiniLM-L6-v2)"]
    RAG --> LLM["Gemini 2.5 Flash (models.generate_content) + Retrieval Fallback"]
    AUTH --> DB[("MySQL 8.0 (healthcare_db, 20 Tables, 18 FKs)")]
    ML --> DB
    LLM --> DB
```

## Layers
1. **Presentation (`frontend/`):** Streamlit multipage app with shared design tokens (`frontend/components/style.py`), Plotly charts, and Bearer JWT session state.
2. **API & Security (`backend/main.py`, `backend/routes/`):** FastAPI with CORS restrictions, process-local sliding-window rate limiting, security headers (`X-Content-Type-Options`, `X-Frame-Options`), and RBAC enforcement (`patient`, `doctor`, `admin`).
3. **AI/ML Services (`backend/services/`):** Isolated inference services for tabular disease screening, blood cell classification + Grad-CAM, SHAP/LIME XAI, Medical/PubMedBERT NLP, and Gemini + FAISS RAG chatbot.
4. **Persistence (`database/`):** MySQL 8.0 (`healthcare_db`) storing users, profiles, health records, predictions, doctor approvals, patient consent, consultations, chat sessions/messages, audit logs, and revoked tokens.
