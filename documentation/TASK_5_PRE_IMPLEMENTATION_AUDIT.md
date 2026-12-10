# Task 5 – Pre-Implementation Audit (`TASK_5_PRE_IMPLEMENTATION_AUDIT.md`)

**Project:** MediAssist AI (`D:\python_ml_project`)  
**Scope:** Complete read-only audit of frontend pages, shared components, backend routes/services, database migrations, RBAC, and E2E suites prior to Task 5 UI/UX & Full System Integration.  
**Database & Backend Schema Modified During Audit:** None (read-only audit).

---

## 1. Existing Page Inventory (`frontend/`)

| Page File | Route / Purpose | Uses `inject_global_css` & `render_sidebar` | Notes |
|---|---|---|---|
| `frontend/app.py` | Main entry point & Home Dashboard | Yes (`active_page="home"`) | Shows Active ML Models, Health Records, Total Predictions, Latest Assessment, 4 Quick Actions, Model Evaluation chart, Recent Prediction Activity, Prediction Timeline |
| `frontend/pages/home.py` | Direct `/home` wrapper | Delegates to `render_home_dashboard()` | Mirrors `frontend/app.py` |
| `frontend/pages/dashboard.py` | Patient Dashboard & Records | Yes (`active_page="dashboard"`) | Profile, Health Records, Prediction History, Plotly distribution/timeline charts, CSV downloads |
| `frontend/pages/login.py` | Sign In | Yes (`active_page="login"`) | Role-aware login (`auth_token`, `user_role`, `user_id`) |
| `frontend/pages/register.py` | Patient / Doctor Registration | Yes (`active_page="register"`) | Public patient registration; doctor application path |
| `frontend/pages/health_information.py` | Health Intake Form | Yes (`active_page="health_info"`) | Saves to `/api/health/save` |
| `frontend/pages/disease_prediction.py` | 8-Model Disease Screening | Yes (`active_page="prediction"`) | Heart, Cleveland Heart, Diabetes, Liver, Kidney, NHANES, Obesity, Blood Cell Cancer |
| `frontend/pages/ai_chatbot.py` | RAG Healthcare Chatbot | Yes (`active_page="chatbot"`) | Retrieval-only fallback + FAISS/SentenceTransformer + sessions |
| `frontend/pages/ml_comparison.py` | ML Model Comparison & Analytics | Yes (`active_page="ml_comparison"`) | Cross-validation, learning/calibration/threshold charts, experiment history |
| `frontend/pages/patient_doctor_requests.py` | My Doctor Requests & Consent | Yes (`active_page="doctor_requests"`) | Approve/reject/revoke doctor assignments & view consultations |
| `frontend/pages/doctor_portal.py` | Doctor Portal | Yes (`active_page="doctor_portal"`) | Doctor profile, patient assignment requests, consented records, consultation notes |
| `frontend/pages/admin_portal.py` | Admin Portal | Yes (`active_page="admin_portal"`) | Users, doctor verification, hospitals, chatbot KB, ML governance, audit logs |
| `frontend/pages/hospitals.py` | Smart Hospital Finder | Yes (`active_page="hospitals"`) | Search by city/area/PIN/specialty/type/emergency/verified + Haversine |
| `frontend/pages/medicine_information.py` | Medicine Information | Yes (`active_page="medicine"`) | Educational medicine search |
| `frontend/pages/precautions.py` | Health Precautions | Yes (`active_page="precautions"`) | Disease precaution guidance |
| `frontend/pages/wellness.py` | Wellness Guidance | Yes (`active_page="wellness"`) | Preventive wellness tips |

---

## 2. Existing Module Inventory

- **Frontend Components (`frontend/components/`):**
  - `style.py` (`COLORS`, `inject_global_css`), `header.py` (`render_page_header`), `sidebar.py` (`render_sidebar`, `safe_page_link`, `PATIENT_NAV_ITEMS`, `DOCTOR_NAV_ITEMS`, `ADMIN_NAV_ITEMS`), `metric_card.py` (`render_metric_card`), `result_card.py`, `prediction_card.py`, `chart_components.py`, `ml_comparison_charts.py`, `chatbot_components.py`, `doctor_components.py`, `admin_components.py`, `api_client.py` (`api_get`, `api_post`, `api_put`, `api_patch`, `api_delete`, `_auth_headers`), `__init__.py`.
- **Backend Routes (`backend/routes/`):**
  - `users.py`, `health.py`, `prediction.py`, `medicines.py`, `precautions.py`, `wellness.py`, `hospitals.py`, `chatbot.py`, `ml_comparison.py`, `doctor.py`, `consent.py`, `admin.py`.
- **Backend Services (`backend/services/`):**
  - `auth.py`, `rbac_service.py` (HMAC-SHA256 Bearer tokens, MySQL `revoked_tokens`, `authorize_patient_clinical_access`), `audit_service.py`, `doctor_service.py`, `prediction_service.py`, `chatbot_service.py`, `chat_storage.py`, `rag_service.py`, `embedding_service.py`, `safety_service.py`, `hospital_service.py`, `ml_comparison_service.py`, `experiment_storage.py`.
- **Database (`healthcare_db`, MySQL Port `3307`, 20 tables, 18 FKs):**
  - Core + Task 1–4.1 migrations (`database/migrate_rbac_portals.py`, `database/migrate_hospitals.py`, `database/healthcare_database.sql`).
- **E2E Test Suites (all currently passing, 50/50 checkpoints):**
  - `test_security_hardening_e2e.py` (6/6), `test_doctor_admin_portals_e2e.py` (12/12), `test_smart_hospital_finder_e2e.py` (6/6), `test_ml_comparison_e2e.py` (5/5), `test_chatbot_e2e.py` (6/6), `test_new_lifecycle_e2e.py` (15/15).

---

## 3. Current UI Design Assessment

- **Strengths:** Clean card-based layout (`.hc-card`, `.hc-header`), Inter/Poppins Google Fonts, consistent `render_sidebar` and `render_page_header` usage across all 16 page files.
- **Design Token Drift (`frontend/components/style.py`):**
  - `background` is `#F7F9FC` instead of Task 5's `#F7FAFE`.
  - `success` is `#10B981` instead of `#16A34A`.
  - `danger` is `#EF4444` instead of `#DC2626`.

---

## 4. Navigation, API Integration & Existing Bugs Identified

1. **Sidebar Role Badge Bug (`frontend/components/sidebar.py:95-96`):**
   - Hardcodes `"Signed In Patient"` even when a `doctor` or `admin` is logged in. Should dynamically render `Signed In Patient`, `Signed In Doctor`, or `Signed In Admin` based on `user_role`.
2. **Raw `requests.delete` Bypassing `api_client.py`:**
   - `frontend/pages/ai_chatbot.py:100` and `frontend/pages/ml_comparison.py:274` call `requests.delete(...)` directly instead of `api_delete(...)`, bypassing centralized error handling and `_auth_headers()` Bearer injection.
3. **Patient Dashboard Gaps (`frontend/app.py` & `frontend/pages/dashboard.py`):**
   - Missing current date, profile completion status indicator, active doctor connections KPI, and integrated **My Doctors**, **My Consultations**, **AI Healthcare Chatbot**, and **Wellness/Health Guidance** sections/quick-links.
   - Missing health-record trend Plotly visualizations alongside existing prediction charts.
4. **Role Navigation Completeness (`frontend/components/sidebar.py`):**
   - `DOCTOR_NAV_ITEMS` and `ADMIN_NAV_ITEMS` omit quick links to `Wellness Guidance` / `AI Chatbot` (for Admin) or a clear role home overview.

---

## 5. Recommended Improvements & Target Files for Task 5

| Area | Planned Improvement | Target Files |
|---|---|---|
| Design System | Align `COLORS` to Task 5 palette (`#F7FAFE`, `#16A34A`, `#DC2626`), refine card/button/badge consistency without duplicating `style.py` / `metric_card.py` | `frontend/components/style.py`, `frontend/components/metric_card.py`, `frontend/components/header.py`, `frontend/components/__init__.py` |
| Sidebar & Auth UI | Fix hardcoded `"Signed In Patient"` label for Doctor/Admin roles; refine role nav items | `frontend/components/sidebar.py` |
| API Client Consistency | Replace raw `requests.delete` calls with `api_delete` | `frontend/pages/ai_chatbot.py`, `frontend/pages/ml_comparison.py` |
| Patient Dashboard | Add greeting + current date + profile completion status, active doctor connections KPI, My Doctors & My Consultations summaries, Chatbot/Hospital/Guidance links, and Plotly health-record charts | `frontend/app.py`, `frontend/pages/dashboard.py`, `frontend/components/chart_components.py` |
