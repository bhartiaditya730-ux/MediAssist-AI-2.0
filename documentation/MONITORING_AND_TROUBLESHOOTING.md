# Monitoring & Troubleshooting Guide

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)

---

## 1. Health & Readiness Monitoring

| Endpoint | Purpose | Expected Response |
|---|---|---|
| `GET /api/health` | Liveness probe (process alive) | `200 {"status": "healthy", "service": "backend"}` |
| `GET /api/ready` | Readiness probe (verifies MySQL `SELECT 1`) | `200 {"status": "ready", "database": "connected", "env": "..."}` or `503` if DB unavailable |
| `GET /api/chatbot/health` | Vectorstore & LLM mode status | `200` with `vectorstore_ready`, `mode` (`gemini` or `retrieval_fallback`) |

---

## 2. Structured Logging Policy

- Configured via `setup_logging()` in `backend/config.py` (`LOG_LEVEL`, default `INFO`).
- Format: `%(asctime)s | %(levelname)s | %(name)s | %(message)s`.
- **Never logged:** `.env` secrets, `MYSQL_PASSWORD`, `AUTH_SECRET_KEY`, `GEMINI_API_KEY`, Bearer tokens, or raw patient-identifiable health payloads.
- **500 Shield:** Unhandled exceptions are caught by `safe_global_exception_handler` in `backend/main.py`, logged server-side by exception class/route, and returned to clients as generic HTTP `500` JSON (`{"detail": "Internal server error. Please try again later."}`).

---

## 3. Common Issues & Solutions

| Symptom | Likely Cause | Resolution |
|---|---|---|
| `RuntimeError: Invalid production configuration` on startup | `APP_ENV=production` with missing/placeholder `AUTH_SECRET_KEY` or `MYSQL_PASSWORD` | Set strong non-placeholder values in `.env` (`AUTH_SECRET_KEY` >= 24 chars). |
| `GET /api/ready` returns `503` | MySQL service stopped or wrong `MYSQL_PORT` (expected `3307` locally) | Start MySQL 8.0 service and verify `.env` `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`. |
| `429 Too Many Requests` | Process-local rate limiter triggered (`RATE_LIMIT_AUTH_PER_MIN` / `RATE_LIMIT_API_PER_MIN`) | Wait 60s or tune rate-limit env vars; for multi-worker production, enforce limits at Nginx/reverse proxy. |
| Chatbot runs in `retrieval_fallback` | `GEMINI_API_KEY` unset or invalid | Expected safe fallback; set a valid `GEMINI_API_KEY` in `.env` for live generation. |
| `os error 1455` (Windows paging file) during heavy PyTorch tests | Running multiple Torch/Transformer suites simultaneously | Run `test_transformer_nlp_e2e.py` standalone rather than concurrently with other heavy suites. |
