# Task 7 – Real Browser Visual & Functional QA Report (`TASK_7_BROWSER_VISUAL_QA_REPORT.md`)

**Project:** MediAssist AI (`D:\python_ml_project`)  
**Browser & Automation Tool:** Playwright `1.65.2` driving Microsoft Edge Chromium (`channel="msedge"`, headless) inside `.\venv\Scripts\python.exe`.  
**Screenshots Directory:** `D:\python_ml_project\documentation\browser_test_screenshots\`

---

## 1. Coverage Distinction

### Pages Actually Visited in Playwright (`16/16`, `0` Horizontal Overflows, `0` Uncaught Page Errors)
1. `frontend/app.py` (`/` — Desktop `1440×900`, Laptop `1366×768`, Tablet `768×1024`, Mobile `390×844`)
2. `frontend/pages/home.py` (`/home` — Desktop)
3. `frontend/pages/login.py` (`/login` — Desktop, used for Patient, Doctor, and Admin logins)
4. `frontend/pages/register.py` (`/register` — Desktop)
5. `frontend/pages/dashboard.py` (`Patient Profile` via authenticated sidebar nav — Desktop & Mobile `390×844`)
6. `frontend/pages/ai_chatbot.py` (`AI Healthcare Chatbot` via authenticated sidebar nav — Desktop)
7. `frontend/pages/hospitals.py` (`Smart Hospital Finder` via authenticated sidebar nav — Desktop)
8. `frontend/pages/ml_comparison.py` (`ML Model Comparison` via authenticated sidebar nav — Desktop)
9. `frontend/pages/patient_doctor_requests.py` (`My Doctor Requests` via authenticated sidebar nav — Desktop)
10. `frontend/pages/disease_prediction.py` (`Disease Prediction` via authenticated sidebar nav — Desktop)
11. `frontend/pages/health_information.py` (`Health Information` via authenticated sidebar nav — Desktop)
12. `frontend/pages/medicine_information.py` (`Medicine Information` via authenticated sidebar nav — Desktop)
13. `frontend/pages/precautions.py` (`Precautions` via authenticated sidebar nav — Desktop)
14. `frontend/pages/wellness.py` (`Wellness Guidance` via authenticated sidebar nav — Desktop)
15. `frontend/pages/doctor_portal.py` (`Doctor Portal` via authenticated sidebar nav — Desktop)
16. `frontend/pages/admin_portal.py` (`Admin Portal` via authenticated sidebar nav — Desktop)

### Pages Visually Inspected via Saved Screenshots (`9` PNG Files)
- `home_desktop.png` (`1440×900`)
- `home_mobile.png` (`390×844`)
- `patient_dashboard_desktop.png` (`1440×900`, signed in as `Aarav Sharma (Demo)`)
- `patient_dashboard_mobile.png` (`390×844`, signed in as `Aarav Sharma (Demo)`)
- `chatbot_desktop.png` (`1440×900`, signed in, showing retrieval-only banner & safety response)
- `hospital_finder_desktop.png` (`1440×900`, signed in, showing search filters & 5 listings)
- `ml_comparison_desktop.png` (`1440×900`, signed in)
- `doctor_dashboard_desktop.png` (`1440×900`, signed in as `Dr. Neha Kulkarni (Demo)`)
- `admin_dashboard_desktop.png` (`1440×900`, signed in as `Demo Admin (Fictional)`)

### Pages Functionally Tested in Browser
- UI form authentication (`Login` -> `Sign In` -> `Logout`) across Patient, Doctor, and Admin roles.
- Role-specific sidebar navigation (`Patient Profile`, `Doctor Portal`, `Admin Portal`, `AI Healthcare Chatbot`, `Smart Hospital Finder`, `ML Model Comparison`, `My Doctor Requests`, `Disease Prediction`, `Health Information`, `Medicine Information`, `Precautions`, `Wellness Guidance`).

---

## 2. Viewports Tested

| Viewport | Dimensions | Pages Verified | Overflow (`scrollWidth > innerWidth`) |
|---|---|---|---|
| Desktop | `1440 × 900` | All `16` pages | `0` |
| Laptop | `1366 × 768` | Home Dashboard | `0` |
| Tablet | `768 × 1024` | Home Dashboard | `0` |
| Mobile | `390 × 844` | Home Dashboard & Authenticated Patient Dashboard | `0` |

---

## 3. Visual Bug Discovered and Fixed

- **Duplicate `"Dr. "` Prefix (`frontend/components/doctor_components.py`):** Visual inspection of `doctor_dashboard_desktop.png` revealed `"Dr. Dr. Neha Kulkarni (Demo)"` when `name` already began with `"Dr."`. Fixed via `_format_doctor_name()`, restarted Streamlit (`task-2091`), and re-verified (`Doctor text check (no double Dr.): True`).

---

## 4. Regression & Integrity Results (Post-Fix)

- **E2E Suites (`task-2084`, Exit Code `0`):**
  - `test_doctor_admin_portals_e2e.py`: `12/12` passed, `0` failed, `0` skipped, exit `0`
  - `test_security_hardening_e2e.py`: `6/6` passed, `0` failed, `0` skipped, exit `0`
  - `test_smart_hospital_finder_e2e.py`: `6/6` passed, `0` failed, `0` skipped, exit `0`
  - `test_ml_comparison_e2e.py`: `5/5` passed, `0` failed, `0` skipped, exit `0`
  - `test_chatbot_e2e.py`: `6/6` passed, `0` failed, `0` skipped, exit `0`
  - `test_new_lifecycle_e2e.py`: `15/15` passed, `0` failed, `0` skipped, exit `0`
- **Streamlit `AppTest`:** `16/16` pages passed, `0` exceptions.
- **Database Integrity:** `0` orphan rows; `7/7` original MySQL users preserved.

---

## 5. Observed Network / Console Warnings & Outstanding Issues

1. **External Font Request Aborts (`3` `net::ERR_ABORTED` on `fonts.gstatic.com` `.woff2`):** Occurred during rapid route transitions in headless Edge (`task-2106`); CSS falls back cleanly to system sans-serif fonts.
2. **Streamlit `404 (Not Found)` Console Messages (`6` logged in `task-2106`):** Emitted during direct sub-route navigation (`/register`, `/home`) with `0` uncaught JS `pageerror`s and `0` broken UI widgets.
3. **Viewport Scope Note:** Laptop (`1366×768`) and Tablet (`768×1024`) were checked on Home Dashboard, Mobile (`390×844`) on Home & Patient Dashboard, and all `16` pages on Desktop (`1440×900`).
4. **Chatbot & Hospital Demo Scope:** Chatbot runs in `retrieval_fallback` mode without an external LLM API key; seeded hospital listings remain `DEMO DATA (UNVERIFIED)`.
