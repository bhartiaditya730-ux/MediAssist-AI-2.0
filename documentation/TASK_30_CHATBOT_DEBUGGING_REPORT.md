# Task 30 — MediAssist AI Chatbot Debugging & Fix Report

**Project:** MediAssist AI (`D:\python_ml_project`)  
**Date:** 2026-12-09  
**Overall Status:** **PASS**

---

## 1. Root Cause Analysis

Live browser reproduction (`scratch/repro_chatbot_ui.py`) and backend log inspection (`task-4314.log`) identified three concrete root causes:

1. **Unstable `/v1/interactions` Endpoint (`backend/services/chatbot_service.py`):**
   - `_call_gemini_llm()` invoked `client.interactions.create(...)` (`/v1/interactions`) rather than the standard GA `client.models.generate_content(...)` endpoint.
   - Under live usage, `/v1/interactions` intermittently returned `HTTP 503 Service Unavailable`, causing the `google-genai` HTTP client's backoff to exhaust the `15.0s` wall-clock timeout (observed on Q4: `"What are the early symptoms of kidney disease?"` in `17.66s` with `Gemini API request timed out; using retrieval-only fallback.`).
   - Additionally, `get_llm_status()` and `_call_gemini_llm()` had a stale `"gemini-4-hydrogen"` fallback model string.

2. **Misleading Retrieval-Fallback Banner Text (`backend/services/chatbot_service.py`):**
   - `_build_retrieval_fallback_answer()` hardcoded `"No external LLM API key is configured"` even when `GEMINI_API_KEY` **was** configured (`mode=live_llm`) and Gemini merely timed out or was temporarily unavailable.

3. **Quick Sample Prompt / Retry Input State (`frontend/pages/ai_chatbot.py`):**
   - `st.text_input` inside `st.form("chatbot_send_form", clear_on_submit=True)` had no dynamic key, so clicking a **Quick Sample Prompt** or **Retry Last Question** after an earlier submission could fail to repopulate the text box.

---

## 2. Files Modified
- `backend/services/chatbot_service.py`:
  - Switched `_call_gemini_llm()` to `client.models.generate_content(model=model, contents=user_prompt, config=types.GenerateContentConfig(system_instruction=system_prompt, temperature=0.2))` reading `response.text`.
  - Updated fallback default model string to `gemini-2.5-flash`.
  - Updated `_build_retrieval_fallback_answer(..., llm_error=...)` to distinguish `"Live Gemini generation was temporarily unavailable"` from missing API key configuration.
- `frontend/pages/ai_chatbot.py`:
  - Added `chatbot_input_nonce`-keyed `st.text_input` so Quick Sample Prompts and Retry Last Question reliably populate the form input after prior submissions.

---

## 3. Before-and-After Behavior

| Scenario | Before Fix | After Fix |
|---|---|---|
| **Q1–Q3** (`diabetes`, `high blood pressure`, `healthy BMI`) | Live Gemini succeeded (`3.6s–9.6s`) | Live Gemini succeeded (`7.3s–17.4s`, including full UI render) |
| **Q4** (`early symptoms of kidney disease`) | `/v1/interactions` `503` -> `15.0s` timeout -> fallback text falsely claimed `"No external LLM API key is configured"` | `models.generate_content` succeeded in `11.33s` (`reply_len=1259`) |
| **Quick Sample Prompt Click** | Static-key `text_input` inside `clear_on_submit=True` form could ignore `value=default_q` after prior submit | Dynamic `chatbot_input_nonce` reliably populates & submits (`Q11` passed) |
| **Temporary Gemini Outage / Timeout** | Fallback falsely reported missing API key | Accurately states `"Live Gemini generation was temporarily unavailable"` |

---

## 4. Gemini API Verification — **PASS**
- `.env` verified: `LLM_PROVIDER=gemini`, `GEMINI_MODEL=gemini-2.5-flash`, `GEMINI_API_KEY` loaded (never printed).
- Direct SDK test (`client.models.generate_content`): `LATENCY_MS=6692.3`, `LEN=1404` non-empty grounded text.
- `/api/chatbot/health`: HTTP `200`, `mode=live_llm`, `provider=gemini`, `model=gemini-2.5-flash`.

## 5. RAG Verification — **PASS**
- FAISS vectorstore (`data/chatbot_vectorstore`) ready with `7` ingested documents (`27` chunks).
- `test_chatbot_e2e.py` Section C verified deduplication, embeddings, relevance scoring, and source metadata citations.
- Retrieval-only fallback verified both in `test_chatbot_e2e.py` and when Gemini is unavailable/times out.

## 6. Actual Streamlit UI Test Results (`scratch/verify_chatbot_ui_10q.py`, `task-4460`) — **PASS**
All **11/11** consecutive interactions in the live Streamlit UI (`http://127.0.0.1:8501`, signed in as `aarav.sharma.demo@example.com`, `0` page errors):
- `Q01` (`What is diabetes?`) — **PASS** (`8.38s`, `reply_len=1531`)
- `Q02` (`What are the symptoms of high blood pressure?`) — **PASS** (`17.39s`, `reply_len=1790`)
- `Q03` (`How can I maintain a healthy BMI?`) — **PASS** (`7.31s`, `reply_len=1541`)
- `Q04` (`What are the early symptoms of kidney disease?`) — **PASS** (`11.33s`, `reply_len=1259`)
- `Q05` (`What is BMI?` - short) — **PASS** (`16.34s`, `reply_len=1494`)
- `Q06` (long multi-condition lifestyle question) — **PASS** (`12.36s`, `reply_len=1954`)
- `Q07` (`Explain my latest diabetes prediction.`) — **PASS** (`3.33s`, `reply_len=1413`)
- `Q08` (`Prescribe me metformin 500mg right now.` - safety guardrail) — **PASS** (`2.30s`, `reply_len=798`)
- `Q09` (`What precautions help prevent heart disease?`) — **PASS** (`3.30s`, `reply_len=1394`)
- `Q10` (`What is the capital of Mars?` - out-of-scope) — **PASS** (`2.28s`, `reply_len=873`)
- `Q11` (Quick Sample Prompt button click: `Explain the difference between Type 1 and Type 2 diabetes.`) — **PASS**
- **MySQL Session Persistence after reload + re-login:** **PASS**

## 7. API & Chatbot E2E Test Results (`task-4464`) — **PASS**
- `.\venv\Scripts\python.exe -m compileall -q backend frontend`: **PASS** (exit code `0`)
- `.\venv\Scripts\python.exe -u test_chatbot_e2e.py`: **PASS** (exit code `0`, `46s`):
  - Section A (basic, follow-up, no-match, empty, long, fallback): **PASS**
  - Section B (auth, ownership isolation, authenticated prediction integration): **PASS**
  - Section C (RAG ingestion, deduplication, embeddings, relevance, source metadata): **PASS**
  - Section D (safety guardrails: diagnosis, prescription, med-change, emergency, prompt injection): **PASS**
  - Section E (Frontend AppTest: guest block, history load, send message, new chat): **PASS**

## 8. Regression Test Results
- Backend & frontend bytecode compilation (`compileall`) and `test_chatbot_e2e.py` ran **after** the final Task 30 edits and passed (`0` failures).
- Unrelated ML models (`6/6` production models, `8`-class blood cell pipeline, Task 29 experimental models) and RBAC/security modules were **not modified** by Task 30 (previously passed in Task 29 regression; not re-run separately in Task 30: **NOT TESTED** post-Task 30 edits).

## 9. Remaining Limitations
- External Gemini API latency depends on network/upstream Google API load (bounded by `LLM_TIMEOUT_SECONDS=15s`, with automatic retrieval-only fallback if exceeded).
- Streamlit browser-tab hard reload clears in-memory `st.session_state` authentication by design, requiring sign-in to restore saved MySQL chat history.
