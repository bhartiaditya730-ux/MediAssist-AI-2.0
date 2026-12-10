# AI Healthcare Chatbot — RAG Architecture

**Project:** MediAssist AI (`D:\python_ml_project`)  
**Component:** Retrieval-Augmented Generation (RAG) Healthcare Educational Assistant

---

## 1. What is RAG and Why Is It Used Here?

**Retrieval-Augmented Generation (RAG)** combines semantic information retrieval with natural-language response generation. Instead of relying purely on an LLM's parametric memory (which can hallucinate medical facts or fabricate citations), RAG retrieves relevant passages from a curated, authoritative knowledge base first and grounds every response in those passages and real source URLs.

---

## 2. End-to-End Architecture

```
Streamlit UI (frontend/pages/ai_chatbot.py)
        |
        v  (REST JSON over HTTP 8000)
FastAPI Router (backend/routes/chatbot.py)
        |
        v
Chatbot Service (backend/services/chatbot_service.py)
        |---> Safety Guardrails (backend/services/safety_service.py)
        |---> Authenticated ML Prediction Lookup (MySQL prediction_history)
        |---> RAG Retrieval Pipeline (backend/services/rag_service.py)
        |        |---> SentenceTransformer Embeddings (all-MiniLM-L6-v2)
        |        |---> Persistent FAISS Vector Index (data/chatbot_vectorstore/)
        |        +---> Authoritative Knowledge Base (WHO, CDC, NIH, MedlinePlus)
        |---> LLM Provider (OpenAI-Compatible API) OR Retrieval-Only Fallback
        |
        v
MySQL Conversation Persistence (chat_sessions & chat_messages)
```

---

## 3. Core Pipeline Stages

1. **Knowledge Ingestion (`scripts/ingest_chatbot_knowledge.py`):**
   - Reads `data/chatbot_knowledge/sources_metadata.json` and curated Markdown documents under `data/chatbot_knowledge/docs/`.
   - Deduplicates documents by `doc_id` and SHA-256 content hash (`ingestion_manifest.json`).
   - Splits documents into overlapping paragraph-aware chunks (~520 chars, ~80 char overlap).
2. **Embeddings & Vector Retrieval (`embedding_service.py`, `rag_service.py`):**
   - Encodes chunks into L2-normalized dense vectors using a cached `SentenceTransformer` (`all-MiniLM-L6-v2`) instance.
   - Persists a FAISS `IndexFlatIP` index (`data/chatbot_vectorstore/index.faiss`) and metadata (`chunks.json`).
   - Filters low-similarity results (`min_score = 0.25`) and sanitizes retrieved text against prompt-injection patterns.
3. **Authenticated ML Prediction Integration:**
   - Queries `prediction_history` strictly `WHERE user_id = %s` when the user asks about their saved screening results, returning the actual stored assessment, probability, model name, timestamp, and limitations.
4. **LLM Generation vs. Retrieval-Only Fallback:**
   - If `LLM_PROVIDER` and `LLM_API_KEY` (or `OPENAI_API_KEY`) are configured, sends grounded context (without user PII) to the OpenAI-compatible `/chat/completions` endpoint.
   - If no key is configured or the provider is unavailable, runs **Retrieval-Only Fallback Mode**, returning grounded knowledge-base passages and real source citations transparently.
5. **MySQL Chat History & Ownership (`chat_storage.py`):**
   - Stores sessions in `chat_sessions` and messages + source metadata in `chat_messages`, with foreign keys to `users.user_id` (`ON DELETE CASCADE`) and parameterized SQL queries enforcing `user_id` ownership.
