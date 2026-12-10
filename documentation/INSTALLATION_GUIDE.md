# Installation Guide (Windows) — MediAssist AI 2.0

## Prerequisites
- **Python:** 3.10–3.12
- **MySQL:** MySQL 8.0+ (default local port `3307` in `.env.example`, configurable via `MYSQL_PORT`)
- **Google Gemini API Key:** Optional for live LLM mode (chatbot automatically falls back to FAISS retrieval-only mode if unset)

## 1. Clone & Virtual Environment
```powershell
git clone https://github.com/bhartiaditya730-ux/MediAssist-AI-2.0.git
cd MediAssist-AI-2.0
python -m venv venv
.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 2. Environment Configuration
```powershell
Copy-Item .env.example .env
```
Edit `.env` with your local MySQL credentials, a strong `AUTH_SECRET_KEY`, and your `GEMINI_API_KEY`.

## 3. MySQL Database Setup
```powershell
mysql -h localhost -P 3307 -u root -p < database\healthcare_database.sql
.\venv\Scripts\python.exe database\init_db.py
.\venv\Scripts\python.exe database\migrate_hospitals.py
.\venv\Scripts\python.exe database\migrate_rbac_portals.py
```

## 4. Ingest RAG Knowledge Base
```powershell
.\venv\Scripts\python.exe scripts\ingest_chatbot_knowledge.py
```

## 5. Start Backend & Frontend
```powershell
# Terminal 1 — FastAPI Backend (port 8000)
.\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000

# Terminal 2 — Streamlit Frontend (port 8501)
.\venv\Scripts\python.exe -m streamlit run frontend\app.py --server.address 127.0.0.1 --server.port 8501
```
- Frontend: `http://127.0.0.1:8501`
- API Docs: `http://127.0.0.1:8000/api/docs`
