# Task 13 – Playwright End-to-End & Responsive QA Report

**Project:** MediAssist AI (`D:\python_ml_project`)  
**Verification Date:** 2026-12-06  
**Browser Engine:** Chromium (`channel="msedge"`, headless)  
**Target URL:** `http://127.0.0.1:8501`  
**Status Legend:** `PASS`, `FAIL`, `FIXED`, `BLOCKED`, `NOT TESTED`

---

## 1. Overall Summary

- **Screens / Viewports Checked:** `19`
- **Horizontal Overflows (`scrollWidth > innerWidth + 4`):** `0` (`TASK13_OVERFLOWS: []`)
- **Broken Images (`!complete || naturalWidth === 0`):** `0` (`TASK13_BROKEN_IMGS: 0`)
- **JavaScript Page Errors (`pageerror`):** `0` (`TASK13_PAGE_ERRORS: []`)
- **Final Exit Code:** `0` (`task-2609`, duration `1m28s`)

---

## 2. Detailed Playwright Check Log

| Check Name | Viewport / Scope | Status | Overflow | Broken Images |
| --- | --- | --- | --- | --- |
| `home_desktop_1440x900` | `1440×900` | `PASS` | `False` | `0` |
| `home_laptop_1366x768` | `1366×768` | `PASS` | `False` | `0` |
| `home_tablet_768x1024` | `768×1024` | `PASS` | `False` | `0` |
| `home_mobile_390x844` | `390×844` | `PASS` | `False` | `0` |
| `route_/register` | `1440×900` | `PASS` | `False` | `0` |
| `route_/home` | `1440×900` | `PASS` | `False` | `0` |
| `patient_Home Dashboard` | `1440×900` | `PASS` | `False` | `0` |
| `patient_Patient Profile` | `1440×900` | `PASS` | `False` | `0` |
| `patient_Health Information` | `1440×900` | `PASS` | `False` | `0` |
| `patient_Disease Prediction` | `1440×900` | `PASS` | `False` | `0` |
| `patient_My Doctor Requests` | `1440×900` | `PASS` | `False` | `0` |
| `patient_Medicine Information` | `1440×900` | `PASS` | `False` | `0` |
| `patient_Precautions` | `1440×900` | `PASS` | `False` | `0` |
| `patient_Wellness Guidance` | `1440×900` | `PASS` | `False` | `0` |
| `patient_hospital_search_interactive` | `1440×900` (Search `"New York"`) | `PASS` | `False` | `0` |
| `patient_chatbot_interactive` | `1440×900` (Query `"What is diabetes?"`) | `PASS` | `False` | `0` |
| `patient_blood_cell_interactive` | `1440×900` (Upload `EO_483703.jpg` + Predict) | `PASS` | `False` | `0` |
| `doctor_portal_interactive` | `1440×900` (3 Doctor tabs) | `PASS` | `False` | `0` |
| `admin_portal_interactive` | `1440×900` (5 Admin tabs) | `PASS` | `False` | `0` |
