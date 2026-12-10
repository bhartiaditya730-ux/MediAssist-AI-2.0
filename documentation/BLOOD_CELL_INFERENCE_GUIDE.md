# Blood Cell Inference Guide (`BLOOD_CELL_INFERENCE_GUIDE.md`)

## 1. Backend Service & Endpoints
- **Service:** `backend/services/blood_cell_inference_service.py` (`predict_blood_cell_image()`, `get_blood_cell_model_info()`)
- **Model Info:** `GET /api/ml-comparison/user-projects/blood_cell_classification/model-info` (Bearer auth required)
- **Predict:** `POST /api/ml-comparison/user-projects/blood_cell_classification/predict` (Bearer auth + `user_id` ownership check; accepts `{user_id, filename, image_base64}` for `.jpg`/`.jpeg`/`.png`/`.bmp` under `10 MB`)

## 2. Streamlit UI Flow
1. Sign in and navigate to **ML Model Comparison → 🧠 My Trained ML Projects**.
2. Select **Blood Cell Image Classification**.
3. Upload a blood-cell image in **8-Class Blood Cell Image Prediction** and click **🔍 Predict Blood Cell Class** to view predicted class, confidence, and the 8-class probability distribution chart.
