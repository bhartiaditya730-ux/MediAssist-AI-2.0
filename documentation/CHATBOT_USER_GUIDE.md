# AI Healthcare Chatbot — User & Configuration Guide

## 1. Configuring the Knowledge Base (Required Once)

Run the repeatable ingestion script to build the local FAISS vector store:

```powershell
.\venv\Scripts\python.exe scripts/ingest_chatbot_knowledge.py
```

To force a full rebuild after editing knowledge-base documents:

```powershell
.\venv\Scripts\python.exe scripts/ingest_chatbot_knowledge.py --force
```

---

## 2. Configuring an Optional LLM Provider

By default, if no API key is configured, MediAssist AI runs in **Retrieval-Only Fallback Mode** (no paid API required). To enable live LLM generation with any OpenAI-compatible endpoint, set these variables in your local `.env` (never commit `.env`):

```ini
LLM_PROVIDER=openai
LLM_API_KEY=your_api_key_here
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
LLM_TIMEOUT_SECONDS=15
EMBEDDING_MODEL=all-MiniLM-L6-v2
```

Restart the FastAPI backend after updating `.env`.

---

## 3. Using the AI Healthcare Chatbot in Streamlit

1. Start FastAPI (`port 8000`) and Streamlit (`port 8501`).
2. Sign in on the **Login** page (e.g., using `demo.healthcare@example.com` from `DEMO_CREDENTIALS.local.md`).
3. Click **🤖 AI Healthcare Chatbot** in the left sidebar.
4. Check the top status banner (**Retrieval-Only Fallback Mode** or **Live LLM + RAG Mode**).
5. Type a question or click a quick sample prompt:
   - *General health:* `"What is diabetes?"`, `"What precautions help maintain healthy blood pressure?"`, `"What is BMI?"`
   - *Your saved screenings:* `"Explain my latest diabetes prediction."`
6. Expand **📚 Source References** below any answer to inspect the authoritative WHO/CDC/NIH/MedlinePlus URLs and relevance scores.
7. Use **➕ New Conversation** or **🗑️** in the left panel to manage your private chat history.

---

## 4. Safety Limitations

- The chatbot is an **educational assistant**, not a doctor.
- It refuses requests to diagnose diseases, prescribe medications, or alter prescribed treatments.
- Queries mentioning urgent emergency symptoms (such as chest pain or difficulty breathing) trigger an immediate recommendation to seek emergency medical care.
