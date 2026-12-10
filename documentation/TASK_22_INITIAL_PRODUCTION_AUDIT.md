# Task 22 – Initial Production Readiness Audit

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Phase:** Phase 1 – Complete Project Audit (Read-Only Assessment)  
**Environment:** Windows 11, Python 3.12 (`.\venv\Scripts\python.exe`), FastAPI (`127.0.0.1:8000`), Streamlit (`127.0.0.1:8501`), MySQL 8.0 (`127.0.0.1:3307`), Docker `29.8.1`.

---

## 1. Existing Strengths

1. **Modular Architecture:** Clean separation between Streamlit UI (`frontend/`), FastAPI REST API (`backend/routes/`, `17` routers), business/ML services (`backend/services/`), and MySQL persistence (`backend/database.py`, `database/`).
2. **Authentication, RBAC & Token Revocation:** `backend/services/auth.py` uses `bcrypt` password hashing; `backend/services/rbac_service.py` issues HMAC-SHA256 signed Bearer tokens with persistent MySQL revocation (`revoked_tokens`), doctor admin-approval checks, and patient consent enforcement.
3. **Database Integrity & Pooling:** `healthcare_db` has `18` verified foreign keys (`0` orphans), parameterized SQL queries, and `pool_size=20` with `PoolError` retry in `backend/database.py`.
4. **ML & RAG Safety:** Six validated Scikit-learn pipelines with input range validation, PyTorch DNN / Transformer / Blood Cell CNN services, and FAISS + SentenceTransformer RAG with transparent retrieval-only fallback when Gemini is unavailable.
5. **Comprehensive Test Coverage:** `19` Streamlit AppTests, `6` core E2E suites, Tasks 15–19 advanced E2E suites, and `19` Playwright responsive UI checks.

---

## 2. Security Weaknesses Identified

1. **Exposed API Key in `.env.example` (HIGH):** Line 27 of `.env.example` contains a non-placeholder `GEMINI_API_KEY` value instead of a safe placeholder (`YOUR_GEMINI_API_KEY`).
2. **Silent Ephemeral Auth Secret Fallback in `rbac_service.py` (MEDIUM):** If `AUTH_SECRET_KEY` is unset or still set to a placeholder in production (`APP_ENV=production`), `_get_signing_key()` silently falls back to `_EPHEMERAL_SECRET`, which invalidates tokens across restarts/workers and masks misconfiguration.
3. **Hardcoded CORS & Always-On Swagger/Redoc in `backend/main.py` (MEDIUM):** `allow_origins` is hardcoded rather than env-configurable (`CORS_ALLOW_ORIGINS`), and `/api/docs` + `/api/redoc` remain exposed unconditionally even in production.
4. **Missing Security Headers & Global Exception Shield in `backend/main.py` (MEDIUM):** Responses lack standard security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Cache-Control: no-store` on API responses), and there is no global unhandled-exception handler guaranteeing internal stack traces/DB errors are never leaked.
5. **Deprecated `on_event("startup")` & Dev Reload in `backend/main.py` (LOW):** Uses `@app.on_event("startup")` without shutdown cleanup, and `uvicorn.run("main:app", ..., reload=True)` in `__main__`.
6. **Upload & Rate-Limiting Controls (LOW-MEDIUM):** Need to verify/enforce process-local rate limiting on auth/inference endpoints where appropriate and confirm upload size limits.

---

## 3. Missing Deployment & Operational Configurations

1. **No Production Config Separation:** No `APP_ENV` (`development` vs `production`) validation or fail-fast startup check for mandatory production secrets (`AUTH_SECRET_KEY`, `MYSQL_PASSWORD`, `MYSQL_HOST`, `MYSQL_DATABASE`).
2. **Incomplete `requirements.txt`:** Currently lists `37` lines (missing `torch`, `torchvision`, `transformers`, `shap`, `lime`, `pytest`, etc., and unpinned); no dedicated `requirements.prod.txt` / pinned runtime manifest.
3. **No Database Backup/Restore Tooling:** `mysqldump` and `mysql` CLI are not on Windows `PATH`, and `scripts/` has no automated backup or backup-verification script (`scripts/backup_database.py`, `scripts/verify_database_backup.py` missing).
4. **No Containerization / Deployment Manifests:** No `Dockerfile`, `.dockerignore`, `docker-compose.yml`, or `docker-compose.production.yml` (Docker `29.8.1` is installed and can be evaluated).
5. **No Structured Logging / Monitoring Guide:** Logging uses ad-hoc `print()` / basic module loggers without centralized structured formatting, request-failure tracking, or `documentation/MONITORING_AND_TROUBLESHOOTING.md`.

---

## 4. Environment-Specific Assumptions & Limitations

- **Windows Development Paths & Tools:** Batch scripts (`start_backend.bat`, `start_frontend.bat`) and `.\venv\Scripts\python.exe` assume Windows; `mysqldump` is unavailable on `PATH`.
- **MySQL Port `3307`:** Local MySQL Community Server runs on non-default port `3307` (configured via `.env` `MYSQL_PORT=3307`).
- **CPU-Only Execution:** `CUDA available=False`; deep learning inference runs on CPU.
- **Known Functional Limitations:** Gemini live generation requires a valid API key (falls back to retrieval-only mode otherwise); `obesity_classification` remains `PENDING` (missing dataset); demo hospitals are unverified demo data; disease predictions are educational screening estimates only.
