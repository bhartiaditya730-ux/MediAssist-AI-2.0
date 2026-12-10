# Task 22 – Security Hardening Report

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Status:** **PASS**

---

## 1. Secrets & Environment Audit

- **Tracked / Source Secret Scan:** Scanned `backend/`, `frontend/`, `database/`, `scripts/`, and `.env.example` for API key patterns (`AQ.Ab...`, `AIza...`, `sk-...`).
  - **Finding:** `.env.example` line 27 contained a non-placeholder `GEMINI_API_KEY`.
  - **Resolution:** Replaced with `GEMINI_API_KEY=YOUR_GEMINI_API_KEY` and verified `0` secret matches remain in `.env.example` and all source files.
- **`.gitignore`:** Confirmed `.env`, `.env.local`, `DEMO_CREDENTIALS.local.md`, `backups/`, `*.sql`, `*.log`, and `venv/` are excluded.
- **Production Fail-Safe (`backend/config.py` & `backend/services/rbac_service.py`):**
  - When `APP_ENV=production`, `validate_production_config()` refuses startup if `DEBUG=true`, if `AUTH_SECRET_KEY` is missing/placeholder/`<24` chars, or if `MYSQL_HOST`, `MYSQL_DATABASE`, `MYSQL_USER`, or `MYSQL_PASSWORD` are missing/placeholders.
  - Verified in test: `APP_ENV=production` + placeholder `AUTH_SECRET_KEY` raised `RuntimeError`.
  - `rbac_service._get_signing_key()` refuses placeholder/empty `AUTH_SECRET_KEY` in production instead of falling back to `_EPHEMERAL_SECRET`.

---

## 2. FastAPI Production Hardening (`backend/main.py`)

- **Lifespan Management:** Replaced deprecated `@app.on_event("startup")` with `@asynccontextmanager async def lifespan(...)` running `validate_production_config()`, RAG warmup, and clean shutdown logging.
- **Configurable CORS & Docs:** `CORS_ALLOW_ORIGINS` is env-configurable; `/api/docs`, `/api/redoc`, and `/openapi.json` are disabled automatically when `APP_ENV=production` (unless `ENABLE_API_DOCS=true`).
- **Defensive Security Headers:** Added `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, and `Cache-Control: no-store` on `/api/*`.
- **Process-Local Rate Limiting:** Sliding-window rate limiter (`RATE_LIMIT_AUTH_PER_MIN=120` on `/api/users/login` & `/register`, `RATE_LIMIT_API_PER_MIN=600` on other `/api/*` routes). *Limitation:* process-local memory; multi-worker deployments should enforce rate limits at the reverse proxy (e.g., Nginx).
- **Safe 500 Exception Shield:** `safe_global_exception_handler` logs exception type/route server-side and returns generic `{"detail": "Internal server error. Please try again later."}` without stack traces or DB credentials.
- **Readiness Endpoint:** Added `GET /api/ready` (`SELECT 1` DB check) while preserving `GET /api/health`.
