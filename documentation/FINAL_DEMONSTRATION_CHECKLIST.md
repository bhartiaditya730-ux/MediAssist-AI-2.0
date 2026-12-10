# Final Demonstration Checklist (`FINAL_DEMONSTRATION_CHECKLIST.md`)

1. **Ensure MySQL 8.0.45** is running on port `3307` (`healthcare_db`).
2. **Start FastAPI Backend:**
   ```powershell
   cd D:\python_ml_project
   .\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
   ```
3. **Verify Idempotent Demo Data:**
   ```powershell
   .\venv\Scripts\python.exe scripts/seed_demo_data.py
   ```
4. **Start Streamlit Frontend:**
   ```powershell
   .\venv\Scripts\python.exe -m streamlit run frontend\app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true
   ```
5. **Verified Readiness (MediAssist AI 2.0):**
   - [x] `GET http://127.0.0.1:8000/api/health` and `/api/docs` return `200` (`16` routers, `88` OpenAPI paths).
   - [x] `6/6` core E2E suites pass (`50` pass lines, `exit=0`).
   - [x] `5/5` advanced AI/ML E2E suites pass (`test_dnn_experiments_e2e.py`, `test_medical_nlp_e2e.py`, `test_xai_e2e.py`, `test_transformer_nlp_e2e.py`, `test_advanced_blood_cell_e2e.py`, `exit=0`).
   - [x] `19/19` Streamlit files pass `AppTest` (`0` exceptions).
   - [x] Playwright 4-viewport QA (`19/19` checks, `0` overflows, `0` broken images, `0` JS errors) + Task 17/18/19 UI checks pass.
   - [x] `20` MySQL tables, `18` FKs with `0` orphan rows, `7/7` original user accounts preserved.
   - [x] `6/6` production ML models (`models/`) intact; Blood Cell MLP baseline (`90.75%`, macro F1 `0.8983`) and ResNet18 (`85.71%`, macro F1 `0.8333`) + Grad-CAM verified.
