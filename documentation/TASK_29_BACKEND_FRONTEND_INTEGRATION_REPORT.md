# Task 29 — Backend & Frontend Integration Report

**Status:** COMPLETED (Isolated & Non-Breaking)  
**Production System Impact:** None (`models/` production artifacts, `/api/prediction/predict`, `/api/blood-cell-advanced/predict`, and `obesity_classification` `503` guard remain unchanged)

## 1. Backend Integration (Isolated Endpoints)
- **Service Created:** `backend/services/experimental_models_service.py`
  - Shared importable transformer: `backend/services/ml_transformers.py` (`ZeroToNaNTransformer`), ensuring `models/experimental/diabetes/*.joblib` can be unpickled independently of any training script.
  - Validates tabular clinical inputs against `CLINICAL_BOUNDS` with no silent defaults.
  - Loads `models/experimental/blood_cell/resnet18_6class.pt` (`state_dict`, `classes`, `img_size`) independently.
  - Reports `obesity` explicitly as `BLOCKED / NOT TESTED`.
- **Additive Routes:**
  - `GET /api/prediction/experimental/models` (`backend/routes/prediction.py`) — returns catalog & metrics for Diabetes, Kidney, Blood Cell 6-Class, and Obesity (`BLOCKED / NOT TESTED`).
  - `POST /api/prediction/experimental/predict` (`backend/routes/prediction.py`) — authenticated (`get_current_user` + `user_id` ownership check) isolated tabular inference for `diabetes` or `kidney`.
  - `POST /api/blood-cell-advanced/experimental-6class/predict` (`backend/routes/blood_cell_advanced.py`) — authenticated (`get_current_user` + `user_id` ownership check) isolated 6-class blood cell inference.

## 2. Frontend Integration (Isolated Expanders)
- `frontend/pages/ml_comparison.py`: Added a collapsed expander (`Task 29 — Isolated Experimental Candidates`) displaying the comparison summary table from `/api/prediction/experimental/models`, including Obesity's `BLOCKED / NOT TESTED` state.
- `frontend/pages/advanced_blood_cell_classification.py`: Added a collapsed expander (`Task 29 — Experimental 6-Class Blood Cell Candidate`) allowing optional 6-class inference on the uploaded microscopy image without altering the primary 8-class workflow or Grad-CAM.
