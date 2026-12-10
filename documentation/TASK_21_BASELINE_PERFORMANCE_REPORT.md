# Task 21 – Baseline Performance Report

**Project:** MediAssist AI (`D:\python_ml_project`)  
**Benchmark Date:** 2026-12-07  
**Environment:** Windows 11, Python 3.12, CPU-only (`torch 2.15.0+cpu`, `6` threads), MySQL 8.0 (`3307`)

---

## 1. FastAPI Endpoint Baseline Latency (`127.0.0.1:8000`)

| Endpoint | Samples (`n`) | Median (ms) | p95 (ms) | Min (ms) | Max (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `GET /api/health` | 12 | `3.26` | `25.98` | `2.95` | `27.31` |
| `GET /api/prediction/models` | 12 | `3.58` | `4.81` | `2.73` | `27.17` |
| `GET /api/hospitals/search?city=New+York` | 12 | `17.14` | `29.32` | `5.30` | `31.25` |
| `POST /api/prediction/predict` (`diabetes_pima`) | 12 | `23.25` | `32.44` | `15.13` | `39.65` |
| `POST /api/medical-nlp/extract` | 12 | `7.36` | `22.75` | `6.27` | `25.26` |
| `POST /api/chatbot/chat` (`retrieval_fallback`) | 6 | `30.63` | `41.54` | `27.38` | `45.89` |
| `POST /api/xai/explain` (`diabetes_pima`, `shap`) | 6 | `19.86` | `20.03` | `18.88` | `42.24` |
| `POST /api/transformer-nlp/classify` (`PubMedBERT`) | 6 | `66.02` | `66.94` | `62.45` | `81.75` |
| `POST /api/blood-cell-advanced/predict` (`resnet18`) | 6 | `42.16` | `44.76` | `30.51` | `45.77` |

---

## 2. Concurrency, MySQL, ML & RAG Baseline

- **Concurrent Requests (`18` requests, `6` workers to `/api/prediction/predict`):** `293.58 ms` total, **`all_200: False`** *(pool contention / failures under 6 concurrent workers!)*.
- **MySQL (`healthcare_db`, port `3307`):**
  - `get_connection()` pool cycle: median `0.65 ms`, p95 `0.89 ms`.
  - `prediction_history` by `user_id`: median `2.14 ms`, p95 `3.31 ms`.
  - `hospitals` city `LIKE`: median `1.45 ms`, p95 `1.80 ms`.
- **ML & RAG In-Process:**
  - Cold `load_model("diabetes_pima")`: `1552.59 ms`.
  - Warm `run_validated_inference("diabetes_pima")`: median `5.43 ms`, p95 `5.80 ms`.
  - `retrieve_relevant_chunks("What is diabetes?", top_k=3)`: median `9.49 ms`, p95 `16.32 ms`.
- **Streamlit HTTP (`127.0.0.1:8501`):** median `3.42 ms`, p95 `15.29 ms` (HTTP shell; per-page API metadata calls in `api_client.py` are uncached).

---

## 3. Identified Bottlenecks for Optimization

1. **MySQL Connection Pool Exhaustion Under Concurrency (`all_200: False`):** Small `pool_size` in `backend/database.py` fails concurrent requests when >5 workers hit `/api/prediction/predict` simultaneously.
2. **Uncached Public Metadata in Streamlit (`api_client.py`):** `get_models_status()` makes a fresh HTTP `GET /api/prediction/models` on every Streamlit rerun.
3. **PyTorch Inference Context & Grad-CAM / CNN Overhead:** `blood_cell_cnn_service.py`, `blood_cell_resnet_service.py`, `transformer_classification_service.py`, and `transformer_ner_service.py` use `torch.no_grad()` instead of `torch.inference_mode()` (where no grad is needed), and `xai_service.py` recomputes `get_model_fingerprint()` (SHA-256 over `model.joblib` on disk) on every `/api/xai/explain` call instead of caching the fingerprint in memory!
4. **RAG Query Embedding Cache:** Repeated identical queries to `retrieve_relevant_chunks` re-run `SentenceTransformer.encode()` each time.
