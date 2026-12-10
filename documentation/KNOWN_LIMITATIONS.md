# Known Limitations — MediAssist AI 2.0

1. **Not a Clinical / Diagnostic Tool:** All ML predictions, blood-cell classifications, NLP extractions, and RAG chatbot outputs are strictly for academic and educational demonstration. None have undergone clinical trials or regulatory clearance.
2. **Obesity Classification Blocked:** `ObesityDataSet_raw_and_data_sinthetic.csv` is not distributed; `obesity_classification` remains `pending` and returns HTTP `503`.
3. **Excluded Large Weights & Datasets:** Raw datasets, `*.joblib` / `*.pt` artifacts, and `~415–418 MB` PubMedBERT `.safetensors` checkpoints are excluded from Git due to GitHub's 100 MB limit and upstream dataset licenses.
4. **External Gemini Latency:** Live chatbot responses depend on external Google Gemini API availability; requests exceeding `LLM_TIMEOUT_SECONDS` (default `15s`) automatically fall back to local FAISS retrieval-only mode.
5. **Process-Local Rate Limiter:** FastAPI's in-memory sliding-window rate limiter is single-process; multi-worker deployments should place Redis or a reverse proxy in front.
