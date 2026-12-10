# Explainable AI (XAI) Architecture

## 1. End-to-End Request Flow

```
User / Authorized Request (JWT Bearer Token)
   ↓
POST /api/xai/explain (Pydantic validation + model_id allowlist)
   ↓
xai_service.py (optional prediction_id ownership/consent check)
   ↓
Unmodified Production Pipeline (models/<model_id>/model.joblib)
   ├── Exact Prediction & Probabilities (unchanged)
   ├── shap_explanation_service.py (Linear / Tree / Kernel SHAP)
   ├── lime_explanation_service.py (LimeTabularExplainer)
   └── explanation_summary_service.py (Non-causal plain-language summary)
   ↓
Plotly Visualizations + Educational Disclaimer in Streamlit
```

---

## 2. Isolation & Cache Invalidation

- Production `models/` artifacts are strictly read-only.
- Global feature importance caches and non-PII execution metadata live in `experiments/user_projects/explainable_ai/<model_id>/`.
- Each cache entry stores the SHA-256 `model_fingerprint` of `models/<model_id>/model.joblib` and automatically recomputes if the artifact changes.
- Sensitive patient inputs are never cached or written to shared files/logs.
