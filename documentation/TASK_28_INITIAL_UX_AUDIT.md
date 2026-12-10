# Task 28 – Initial Frontend UX Audit

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Phase:** Phase 1 – Complete Frontend UX Audit (Pre-Edit Assessment)  
**Files Inspected:** `frontend/app.py`, `frontend/components/*`, `frontend/pages/disease_prediction.py`, `frontend/pages/advanced_blood_cell_classification.py`, `frontend/pages/ai_chatbot.py`, `frontend/pages/doctor_portal.py`, `frontend/pages/admin_portal.py`, `frontend/pages/patient_doctor_requests.py`.

---

## 1. Existing UX & Theme Issues Identified

| # | Area / File | Problem Found | Proposed Minimal Fix | Risk |
|---|---|---|---|---|
| 1 | `frontend/components/result_card.py` | Hardcodes `background-color:#FFFFFF` (line 47) and static `COLORS` instead of `get_theme_colors()`, breaking Dark Mode contrast on all 5 ML disease prediction result cards. | Replace with `get_theme_colors()`, remove hardcoded `#FFFFFF`, add clear Input-vs-Output separation, non-diagnostic screening/calibration notice, and clear rerun guidance. | Low |
| 2 | `frontend/components/doctor_components.py` & `admin_components.py` | Check/update static `COLORS` usage so Doctor & Admin KPI cards and status banners respect Light & Dark themes consistently. | Use `get_theme_colors()`. | Low |
| 3 | `frontend/pages/advanced_blood_cell_classification.py` | Upload area lacks explicit file-format/size guidance & limitation card; inference/Grad-CAM feedback can be clearer. | Add clean upload guidance, `st.spinner` progress indicator, and model-limitation disclaimer without changing backend logic. | Low |
| 4 | `frontend/pages/admin_portal.py` | `Approve`/`Reject`/`Suspend` and `Activate`/`Deactivate` buttons call `st.rerun()` immediately, wiping out success/error toast feedback; `/api/admin/users` silently ignores errors. | Persist flash feedback in `st.session_state["admin_flash"]` across `st.rerun()`, surface `/api/admin/users` errors, and add empty states. | Low |
| 5 | `frontend/pages/doctor_portal.py` | Uses static `COLORS` import; can improve loading/empty states and consent-status clarity without altering RBAC. | Use `get_theme_colors()` and consistent empty/status cards. | Low |
| 6 | `frontend/app.py` (Patient Dashboard) | Quick Actions & KPIs already upgraded in Task 27; verify empty/pending vs completed activity distinction and theme consistency. | Minor polish for pending vs completed activity badges where real data exists. | Low |

---

## 2. Preservation Guarantees
- Zero changes to backend APIs, DB schema, JWT/RBAC/consent logic, ML pipelines, or Gemini/RAG architecture.
- All existing `st.session_state` keys, AppTest selectors, and Playwright routes remain intact.
