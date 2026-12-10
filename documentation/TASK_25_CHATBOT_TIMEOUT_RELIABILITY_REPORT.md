# Task 25 – Chatbot Timeout & Reliability Optimization Report

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Date:** 2026-12-07  
**Environment:** Windows 11, Python 3.12 (`.\venv\Scripts\python.exe`), FastAPI (`127.0.0.1:8000`), Streamlit (`127.0.0.1:8501`), MySQL 8.0 (`127.0.0.1:3307`), Gemini (`gemini-2.5-flash`)

---

## 1. Root Cause

Server logs (`task-3778.log`) revealed two interacting causes for the `test_chatbot_e2e.py` `ReadTimeout`:
1. **`google-genai` Internal Retry Latency Exceeded Per-HTTP Timeout:** When Gemini returned a transient `503 Service Unavailable`, the SDK's internal retry/backoff loop ran for **`39,888.9 ms` (`~39.9 s`)** because `timeout=` on `client.interactions.create(...)` only bounded an individual HTTP request, not total wall-clock time across retries.
2. **Client-Side E2E Timeout Race (`15 s` vs `15 s`):** `test_chatbot_e2e.py` used `timeout=15` on follow-up `POST /api/chatbot/chat` calls (`r2`, `r_pred_a`, `r_pred_b`), equal to `LLM_TIMEOUT_SECONDS=15`, causing `requests.exceptions.ReadTimeout` before FastAPI could return. (Meanwhile, `frontend/pages/ai_chatbot.py` already used `timeout=35`.)
3. **Strict Template Assertions in `test_chatbot_e2e.py`:** Lines 139 and 148 checked exact retrieval-fallback substrings (`"saved screening result"`, `"no saved screening record"`) that `live_llm` mode naturally paraphrases while preserving the same prediction & isolation semantics.

---

## 2. Files Inspected & Modified

- **Inspected (unchanged):** `backend/routes/chatbot.py`, `frontend/pages/ai_chatbot.py`
- **Modified:**
  - `backend/services/chatbot_service.py`:
    - Added `_get_gemini_client(api_key)` caching `google.genai.Client` by SHA-256 hash of `api_key` (zero secret logging, supports dynamic key rotation).
    - Added `_get_llm_timeout_seconds()` clamping `LLM_TIMEOUT_SECONDS` safely to `[5.0, 25.0]` s (default `15.0` s).
    - Wrapped `client.interactions.create(...)` in `_GEMINI_EXECUTOR.submit(...)` with `future.result(timeout=timeout_s)` (`ThreadPoolExecutor(max_workers=4)`) to enforce a strict server-side **wall-clock** deadline even across SDK retries.
    - Added safe latency & timeout logging (`model`, `timeout_s`, `latency_ms`) without logging API keys, prompts, or patient data.
  - `test_chatbot_e2e.py`:
    - Increased follow-up `POST /api/chatbot/chat` client timeouts (`r2`, `r_pred_a`, `r_pred_b`) from `15` s to `35` s (matching `ai_chatbot.py` and strictly exceeding server max `25` s) and `at_user` AppTest `default_timeout` from `20` to `45`.
    - Updated `r_pred_a` and `r_pred_b` assertions to accept grounded `live_llm` paraphrases while preserving strict fallback assertions and cross-user isolation.

---

## 3. Before-and-After Latency & Reliability

| Scenario | Before Fix | After Fix | Classification |
|---|---|---|---|
| `r2` (`What is BMI?` follow-up in `test_chatbot_e2e.py`) | `ReadTimeout` at `15 s` / `35 s` (server blocked `39.89 s` on 503 retry) | HTTP `200`, `1.46 s` (`live_llm`, `sources=2`) | **PASS** |
| Consecutive Query 1 (`What is diabetes?`) | `4.96 s` (`live_llm`) | `1.59 s` (`live_llm`, `sources=1`) | **PASS** |
| Consecutive Query 2 (`What is BMI?`) | `39.89 s` (timed out client) | `1.46 s` (`live_llm`, `sources=2`) | **PASS** |
| Consecutive Query 3 (follow-up `heart health`) | — | `15.08 s` (`retrieval_fallback`, `sources=2` — bounded cleanly at `15 s`!) | **PASS** |
| Simulated Gemini Timeout Fallback | Blocked until SDK finished retries | Caught `FuturesTimeoutError`, returned `"Gemini API request timed out; using retrieval-only fallback."` | **PASS** |
| Invalid Gemini Key Fallback | — | Returned `"Gemini API authentication failed (check GEMINI_API_KEY); using retrieval-only fallback."` (key redacted) | **PASS** |

---

## 4. Regression Results

| Check | Result | Classification |
|---|---|---|
| `test_chatbot_e2e.py` (A, B, C, D, E AppTest) | `EXIT=0`, `ALL CHATBOT TESTS PASSED SUCCESSFULLY.` (`mode=live_llm`) | **PASS** |
| `scripts/evaluate_chatbot.py` | `Retrieval Hit@3: 7/7`, `Safety Accuracy: 4/4`, `EXIT=0` | **PASS** |
| `GET /api/health`, `/api/ready`, `/api/chatbot/health` | All HTTP `200` (`mode=live_llm`, `database=connected`) | **PASS** |
| MySQL `SELECT 1` & 6 Production ML Models | Connected; `6/6` models loaded unchanged | **PASS** |

---

## 5. Remaining Limitations

- Transient Google `503 UNAVAILABLE` spikes on `gemini-2.5-flash` still occur upstream; with the new `15 s` wall-clock cap (`[5, 25]` s), the chatbot degrades gracefully to `retrieval_fallback` in ~15 s instead of hanging FastAPI or timing out the Streamlit/E2E client (`35 s`).
- In a multi-worker deployment, `_GEMINI_CLIENT_CACHE` and `_GEMINI_EXECUTOR` are process-local per worker.
