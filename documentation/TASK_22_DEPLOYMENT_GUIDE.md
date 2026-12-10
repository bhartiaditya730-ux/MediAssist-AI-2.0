# Task 22 – Deployment Guide

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Status:** **PARTIAL** *(Local Windows deployment & Docker Compose syntax validated; full `docker build` / container runtime execution `NOT TESTED`)*

---

## 1. Deployment Artifacts Created

- **`requirements.prod.txt`:** Pinned production Python dependencies exported from verified `venv` (`Python 3.12`).
- **`.dockerignore`:** Excludes `.env`, `venv/`, `backups/*.sql`, `DEMO_CREDENTIALS.local.md`, caches, and screenshots.
- **`Dockerfile`:** Python `3.12-slim` image with `curl` healthcheck (`/api/health`); mounts `models/`, `data/`, `experiments/`, `backups/` as runtime volumes (never bakes `.env` or secrets).
- **`docker-compose.yml` & `docker-compose.production.yml`:** Multi-service orchestration (`mysql:8.0`, `backend`, `frontend`). In `docker-compose.production.yml`, MySQL is internal-only (no host port exposure), `APP_ENV=production`, `DEBUG=false`, `ENABLE_API_DOCS=false`, and persistent volumes are configured for MySQL, `models/`, `data/`, `experiments/`, and `backups/`.

---

## 2. Local Windows Production-Style Startup Commands

```powershell
# 1. Start FastAPI backend
.\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000

# 2. Start Streamlit frontend
.\venv\Scripts\python.exe -m streamlit run frontend\app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true
```

---

## 3. Docker Validation Status

- `docker --version`: `Docker version 29.8.1, build 4a63305` (**PASS**).
- `docker compose -f docker-compose.yml config --quiet`: exit `0` (**PASS**).
- `docker compose -f docker-compose.production.yml config --quiet`: exit `0` (**PASS**).
- `docker compose build` / container runtime test: **NOT TESTED** (local Windows + MySQL 8.0 service was used as the active runtime).
