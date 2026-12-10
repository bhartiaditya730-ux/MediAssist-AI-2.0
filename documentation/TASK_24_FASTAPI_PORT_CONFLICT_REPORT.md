# Task 24 – FastAPI Port 8000 Conflict & Live Gemini Verification Report

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Date:** 2026-12-07  
**Environment:** Windows 11, Python 3.12 (`.\venv\Scripts\python.exe`), FastAPI (`127.0.0.1:8000`), Streamlit (`127.0.0.1:8501`), MySQL 8.0 (`127.0.0.1:3307`)

---

## 1. Root Cause

Running `.\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000` failed with `ERROR: [Errno 10048] only one usage of each socket address is normally permitted` because an **earlier MediAssist Uvicorn process** was already bound to `127.0.0.1:8000`. That older process had been started *before* `.env` was saved with `GEMINI_API_KEY`, `LLM_PROVIDER=gemini`, and `GEMINI_MODEL=gemini-2.5-flash`, so its `/api/chatbot/health` endpoint was still reporting `mode: "retrieval_fallback"`.

---

## 2. Process PID and Identification

| Port | PID | Executable | Command Line | Status Before Action |
|---:|---:|---|---|---|
| `8000` | `4612` | `python.exe` | `-m uvicorn backend.main:app --host 127.0.0.1 --port 8000` | Outdated MediAssist backend (`mode: "retrieval_fallback"`) |
| `8501` | `31448` | `python.exe` | `-m streamlit run frontend\app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true` | Healthy MediAssist Streamlit frontend (`200 OK`) — untouched |

---

## 3. Action Taken

1. Terminated **only** the outdated MediAssist Uvicorn process (PID `4612`) cleanly (no broad `taskkill`, Streamlit PID `31448` preserved).
2. Confirmed port `8000` was free (`PORT_8000_FREE`).
3. Restarted FastAPI with the exact command:
   ```powershell
   .\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
   ```
   New Uvicorn listener PID: **`2296`** on `127.0.0.1:8000`.

---

## 4. Verification & Regression Results

| Check | Classification | Observed Result |
|---|---|---|
| **FastAPI Restart & Port 8000 Bind** | **PASS** | Listening on `127.0.0.1:8000` (PID `2296`) |
| **`GET /api/health`** | **PASS** | HTTP `200` |
| **`GET /api/ready`** | **PASS** | HTTP `200` (`{"status":"ready","database":"connected","env":"development"}`) |
| **`GET /api/chatbot/health`** | **PASS** | HTTP `200` (`mode="live_llm"`, `llm_configured=true`, `provider="gemini"`, `model="gemini-2.5-flash"`, `vectorstore_ready=true`) |
| **Streamlit `http://127.0.0.1:8501`** | **PASS** | HTTP `200` (PID `31448`) |
| **`.env` Gemini Configuration** | **PASS** | `LLM_PROVIDER=gemini`, `GEMINI_MODEL=gemini-2.5-flash`, `GEMINI_API_KEY` present (`len=53`, never printed) |
| **Live Gemini + RAG (`_call_gemini_llm`)** | **PASS** | Grounded diabetes query returned `426` chars, `err=None` |
| **Live `POST /api/chatbot/chat`** | **PASS** | HTTP `200`, `mode="live_llm"`, `sources=2`, latency `5.86 s` |
| **Retrieval-Only Fallback** | **PASS** | Verified in `chatbot_service.py` (falls back cleanly on invalid key/error with key redacted) |
| **`test_chatbot_e2e.py`** | **FAIL** | `[PASS]` Section C (RAG) and `Chatbot Health Endpoint: mode=live_llm`, `r1` (`timeout=45`) passed, then `r2` (`What is BMI?`, `timeout=15` at line 85) raised `requests.exceptions.ReadTimeout` at 15s while waiting on live Gemini (`EXIT=1`). |
| **MySQL Connectivity (`SELECT 1`)** | **PASS** | Connected to `healthcare_db` |
| **Production ML Models (`6/6`)** | **PASS** | `DB_AND_PROD_MODELS_OK | count=6` (all 6 models loaded unchanged) |

---

## 5. Remaining Issues

- **Live LLM E2E Client Timeout (`test_chatbot_e2e.py:85`):** `test_chatbot_e2e.py` sets `timeout=15` on follow-up `POST /api/chatbot/chat` calls, which matches the backend's `LLM_TIMEOUT_SECONDS=15` and can trigger a client `ReadTimeout` if a live Gemini call takes ~15s. Raising the test's client timeout above `LLM_TIMEOUT_SECONDS` (e.g., `timeout=30` like `r1`'s `timeout=45`) would allow live Gemini or its server-side fallback to finish returning.
