# Task 26 – Patient Module Test Report

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Status:** **PASS**

---

## 1. Verified Patient Workflows

| Test Case | Evidence Source | Classification |
|---|---|---|
| Patient registration, email validation, duplicate rejection | `test_new_lifecycle_e2e.py` (Test 05), `test_doctor_admin_portals_e2e.py` (01) | **PASS** |
| Login with valid credentials & invalid credential rejection | `test_new_lifecycle_e2e.py`, `test_security_hardening_e2e.py` | **PASS** |
| Logout & persistent MySQL JWT/Bearer token revocation (`revoked_tokens`) | `test_security_hardening_e2e.py` (06), `test_doctor_admin_portals_e2e.py` (25) | **PASS** |
| Patient dashboard, profile, prediction history (`6/6` persisted), chatbot, navigation | `test_new_lifecycle_e2e.py` (Test 14–15), `test_chatbot_e2e.py` (E AppTest) | **PASS** |
| Cross-patient isolation (`403` on Patient B accessing Patient A records/predictions) | `test_security_hardening_e2e.py` (02), `test_new_lifecycle_e2e.py` (Test 13) | **PASS** |
| Unauthenticated access blocked (`401`) on protected endpoints | `test_security_hardening_e2e.py` (01) | **PASS** |
