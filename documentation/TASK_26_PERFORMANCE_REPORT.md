# Task 26 – Performance & Stability Report

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Date:** 2026-12-07  
**Conditions:** Windows 11, Python 3.12, CPU-only (`CUDA available=False`), FastAPI (`127.0.0.1:8000`), Streamlit (`127.0.0.1:8501`), MySQL 8.0 (`127.0.0.1:3307`).

---

## 1. Measured Latencies (Task 26 Modest Probe)

| Metric | `n` | Median | p95 | Comparison vs Task 21 / Task 25 | Classification |
|---|---:|---:|---:|---|---|
| `GET /api/health` | 10 | `15.98 ms` | `19.57 ms` | Consistent with Task 21 after (`15.83 ms` / `16.74 ms`) | **PASS** |
| `GET /api/ready` | 10 | `15.90 ms` | `19.98 ms` | Sub-20 ms DB readiness probe | **PASS** |
| MySQL `get_connection()` | 10 | `0.88 ms` | `1.23 ms` | Faster than Task 21 after (`1.02 ms` / `1.34 ms`) | **PASS** |
| Cold `load_model("diabetes_pima")` | 1 | `1502.92 ms` | — | Includes first sklearn/joblib import (`1552.59 ms` baseline) | **PASS** |
| Warm `load_model` (other 5 models) | 1 each | `2.07–65.97 ms` | — | `heart=14.06`, `cleveland=2.52`, `kidney=2.07`, `liver=65.97`, `nhanes=26.81 ms` | **PASS** |
| `run_validated_inference("diabetes_pima")` | 10 | `4.01 ms` | `4.52 ms` | Improved slightly vs Task 21 after (`4.14 ms` / `6.07 ms`) | **PASS** |
| `retrieve_relevant_chunks` (cached) | 8 | `0.04 ms` | `0.06 ms` | Matches Task 21 after (`0.05 ms` / `0.05 ms`) | **PASS** |
| Streamlit HTTP (`127.0.0.1:8501`) | 8 | `15.39 ms` | `17.35 ms` | Sub-20 ms local HTTP response | **PASS** |
| Live Gemini + RAG Chatbot (Task 25) | 3 | `1.46–1.59 s` (`live_llm`), `15.08 s` (`retrieval_fallback` cap) | — | Wall-clock `[5, 25]` s cap prevents client hangs | **PASS** |
| Concurrent 18 predict requests (Task 21) | 18 | `384.63 ms` total (`18/18` 200) | — | Not re-run in Task 26 to avoid redundant load | **PASS** (historical) |
