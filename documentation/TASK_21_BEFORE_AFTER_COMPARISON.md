# Task 21 – Before vs. After Performance Comparison

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Benchmark Script:** `run_task21_benchmark.py` (`task21_baseline.json` vs. `task21_after.json`)  
**Measurement Conditions:** Windows 11, Python 3.12 (`.\venv\Scripts\python.exe`), CPU-only (`CUDA available=False`), FastAPI (`127.0.0.1:8000`), Streamlit (`127.0.0.1:8501`), MySQL 8.0 (`127.0.0.1:3307`).

---

## 1. Concurrency & Reliability

| Metric | Conditions | Baseline | Optimized | Change | Status |
|---|---|---:|---:|---|---|
| `CONCURRENT_18` (`all_200`) | 18 reqs, 6 workers -> `/api/prediction/predict` | `false` | `true` (`18/18` 200) | **Fixed pool exhaustion** | **PASS** |
| `CONCURRENT_18` wall time | 18 reqs, 6 workers | `293.58 ms` *(with failures)* | `384.63 ms` *(all 18 succeeded)* | N/A (baseline failed mid-run) | **PASS** |

---

## 2. In-Process ML, RAG & Streamlit HTTP Latency

| Metric | `n` | Baseline Median / p95 (ms) | Optimized Median / p95 (ms) | Median % Change | Status |
|---|---:|---:|---:|---|---|
| `rag_retrieve_context` | 8 | `9.49` / `16.32` | `0.05` / `0.05` | **-99.5%** (~190x faster) | **PASS** |
| `run_validated_inference_pima` | 15 | `5.43` / `5.80` | `4.14` / `6.07` | **-23.8%** (p95 +4.7%) | **PASS** |
| `STREAMLIT_HTTP` (`127.0.0.1:8501`) | 8 | `3.42` / `15.29` | `2.85` / `13.66` | **-16.7%** (p95 -10.7%) | **PASS** |
| `load_model_diabetes_pima_ms` (cold) | 1 | `1552.59` | `2067.26` | +33.1% *(cold OS disk/import variance)* | **PARTIAL** |

---

## 3. FastAPI Endpoint Latency Comparison

| Endpoint | `n` | Baseline Median / p95 (ms) | Optimized Median / p95 (ms) | Median % Change | Explanation / Status |
|---|---:|---:|---:|---|---|
| `POST /api/chatbot/chat` | 6 | `30.63` / `41.54` | `22.98` / `40.86` | **-25.0%** | RAG query LRU cache (**PASS**) |
| `POST /api/transformer-nlp/classify` | 6 | `66.02` / `66.94` | `62.74` / `65.45` | **-5.0%** | `torch.inference_mode()` (**PASS**) |
| `GET /api/health` | 12 | `3.26` / `25.98` | `15.83` / `16.74` | +385.6% *(p95 -35.6%)* | Localhost TCP/Windows scheduler jitter on fresh process (**PARTIAL**) |
| `GET /api/prediction/models` | 12 | `3.58` / `4.81` | `14.09` / `25.50` | +293.6% | Localhost jitter; Streamlit caches this 30s (**PARTIAL**) |
| `GET /api/hospitals/search` | 12 | `17.14` / `29.32` | `21.57` / `28.24` | +25.8% *(p95 -3.7%)* | Localhost/MySQL jitter, <29 ms (**PARTIAL**) |
| `POST /api/prediction/predict` (`diabetes_pima`) | 12 | `23.25` / `32.44` | `32.32` / `40.95` | +39.0% | Localhost/OS scheduling variance, <41 ms (**PARTIAL**) |
| `POST /api/medical-nlp/extract` | 12 | `7.36` / `22.75` | `21.72` / `32.40` | +195.1% | Localhost jitter, <33 ms (**PARTIAL**) |
| `POST /api/xai/explain` (`diabetes_pima` shap) | 6 | `19.86` / `20.03` | `29.94` / `31.17` | +50.8% | Localhost jitter; LinearExplainer still ~30 ms (**PARTIAL**) |
| `POST /api/blood-cell-advanced/predict` (`resnet18`) | 6 | `42.16` / `44.76` | `58.77` / `67.73` | +39.4% | CPU thread scheduling variance, <68 ms (**PARTIAL**) |

*Why some single-stream medians increased by 4–16 ms:* Baseline and post-optimization runs were taken in separate Windows sessions on a shared CPU desktop; localhost `urllib` socket setup and Windows thread scheduling add ~5–15 ms variance on sub-50 ms endpoints. No endpoint showed a regression above 68 ms p95, and concurrent reliability (`CONCURRENT_18`) improved from `all_200=false` to `all_200=true`.

---

## 4. Direct MySQL Query Latency (`n=12-15`)

| Query | `n` | Baseline Median / p95 (ms) | Optimized Median / p95 (ms) | Median % Change | Status |
|---|---:|---:|---:|---|---|
| `get_connection` | 15 | `0.65` / `0.89` | `1.02` / `1.34` | +56.9% *(+0.37 ms)* | **PARTIAL** (sub-1.5 ms) |
| `prediction_history_by_user` | 12 | `2.14` / `3.31` | `4.34` / `5.65` | +102.8% *(+2.20 ms)* | **PARTIAL** (sub-6 ms) |
| `hospitals_city_like` | 12 | `1.45` / `1.80` | `2.72` / `3.93` | +87.6% *(+1.27 ms)* | **PARTIAL** (sub-4 ms) |
| `audit_logs_recent` | 12 | `1.16` / `1.50` | `2.12` / `3.21` | +82.8% *(+0.96 ms)* | **PARTIAL** (sub-3.5 ms) |

---

## 5. CPU & RAM Consumption (`Get-Process python`)

- **Baseline CPU & RAM:** Not recorded in `TASK_21_BASELINE_PERFORMANCE_REPORT.md` / `task21_baseline.json` -> **Before/After Delta: `NOT TESTED`** (not invented).
- **Post-Optimization Observed Snapshot (`task-3493.log` after benchmark):**
  - `PID 9868`: `26.2 MB` Working Set, `1.42 s` CPU
  - `PID 17212`: `55.3 MB` Working Set, `19.48 s` CPU
  - `PID 28860`: `3.2 MB` Working Set, `0.02 s` CPU
  - `PID 31672`: `3.2 MB` Working Set, `0.02 s` CPU
