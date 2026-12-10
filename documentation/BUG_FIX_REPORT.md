# Task 6 – Bug-Fix Report (`BUG_FIX_REPORT.md`)

**Project:** MediAssist AI (`D:\python_ml_project`)

| # | Error | Root Cause | Changed Files | Fix | Retest Result |
|---:|---|---|---|---|---|
| 1 | `RuntimeError: Could not authenticate demo admin account` | Pydantic `EmailStr` rejected `.demo@mediassist.local` reserved `.local` TLD | `scripts/seed_demo_data.py`, `documentation/DEMO_DATA_GUIDE.md` | Switched dedicated demo accounts to `.demo@example.com` (RFC 2606) | Passed 2 consecutive runs (`exit=0`, 0 duplicates) |
| 2 | `422 Unprocessable Entity` on `POST /api/prediction/predict` | Seeder sent `model_key` instead of `prediction_type` / `model_choice` | `scripts/seed_demo_data.py` | Updated payload to `prediction_type`, `model_choice`, and exact model feature keys | Passed (`200 OK`, 2 genuine demo predictions stored) |
| 3 | `SyntaxWarning: invalid escape sequence '\S'` | Unescaped `.\venv\Scripts\python.exe` in docstring | `scripts/seed_demo_data.py` | Converted module docstring to raw string `r"""` | Passed cleanly with 0 warnings |
