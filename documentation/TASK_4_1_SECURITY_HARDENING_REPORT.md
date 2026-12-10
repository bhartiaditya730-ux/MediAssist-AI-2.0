# Task 4.1 – Security Hardening & Final Verification Report

**Project:** MediAssist AI (`D:\python_ml_project`)  
**Database:** `healthcare_db` (MySQL Community Server 8.0.45, Port `3307`)  
**Pre-Task 4.1 Backup:** `D:\python_ml_project\backups\pre_task4_1_backup_20261126_000245`

---

## 1. Security Issues Identified

1. **Unauthenticated Legacy Clinical Endpoints:** `/api/health/records/{user_id}` and `/api/prediction/history/{user_id}` previously retained compatibility exceptions allowing unauthenticated access and cross-user reads without Bearer verification.
2. **Ephemeral In-Memory Token Revocation:** `backend/services/rbac_service.py` previously tracked logged-out tokens in an in-memory `_REVOKED_JTIS` set, which cleared whenever FastAPI (`uvicorn`) restarted.
3. **Ephemeral Signing Key Risk Across Restarts:** Without a persistent `AUTH_SECRET_KEY` in `.env`, restarting FastAPI invalidated or rotated the signing key in memory.

---

## 2. Files Modified & Created

### Modified
- `D:\python_ml_project\database\migrate_rbac_portals.py` — Added idempotent `CREATE TABLE IF NOT EXISTS revoked_tokens` (`jti VARCHAR(64) PRIMARY KEY`, `expires_at INT NOT NULL`, `revoked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP`, `INDEX idx_revoked_exp (expires_at)`).
- `D:\python_ml_project\backend\services\rbac_service.py` — Removed `_REVOKED_JTIS`; implemented MySQL-backed `_is_token_revoked(jti)` and `revoke_token(token)` (with `DELETE FROM revoked_tokens WHERE expires_at < %s` cleanup); added `authorize_patient_clinical_access(current_user, target_patient_id, resource_type)`.
- `D:\python_ml_project\backend\routes\health.py` — Enforced `Depends(get_current_user)` + `authorize_patient_clinical_access` on `GET /api/health/records/{user_id}` and `Depends(require_roles("patient"))` + ownership check on `POST /api/health/save`.
- `D:\python_ml_project\backend\routes\prediction.py` — Enforced `Depends(get_current_user)` + `authorize_patient_clinical_access` on `GET /api/prediction/history/{user_id}` and `Depends(require_roles("patient"))` + ownership check on `POST /api/prediction/predict`.
- `D:\python_ml_project\.env` — Configured persistent `AUTH_SECRET_KEY` (value not logged).
- `D:\python_ml_project\test_new_lifecycle_e2e.py` and `D:\python_ml_project\test_chatbot_e2e.py` — Updated regression requests to authenticate with Bearer tokens; `test_new_lifecycle_e2e.py` Test 13 verifies HTTP `403` on cross-user access.
- `D:\python_ml_project\test_ml_comparison_e2e.py` and `D:\python_ml_project\frontend\pages\ml_comparison.py` — Raised HTTP client timeout for `POST /api/ml-comparison/run` to `180s` to accommodate repeated CV + learning-curve computation.
- `D:\python_ml_project\documentation\DOCTOR_ADMIN_IMPLEMENTATION_REPORT.md`, `D:\python_ml_project\documentation\ROLE_BASED_ACCESS_CONTROL_GUIDE.md`, and `D:\python_ml_project\README.md`.

### Created
- `D:\python_ml_project\test_security_hardening_e2e.py` — Dedicated 6-checkpoint security hardening E2E suite.
- `D:\python_ml_project\documentation\TASK_4_1_SECURITY_HARDENING_REPORT.md` — This report.

---

## 3. Database Changes & Integrity Verification

- **New Table:** `revoked_tokens` (`jti varchar(64)` PK, `expires_at int`, `revoked_at timestamp`, secondary index `idx_revoked_exp` on `expires_at`).
- **Total Tables:** `20` tables in `healthcare_db`, `18` foreign-key constraints intact.
- **Idempotent Migration:** Re-running `.\venv\Scripts\python.exe database/migrate_rbac_portals.py` exited `0` (`Task 4 migration complete. Added user columns: []`).
- **Original Accounts Preserved:** All `7/7` pre-existing MySQL users remain intact with `role='patient'` and unchanged password hashes.
- **Expired Revocation Cleanup:** Verified inserting an expired row (`expires_at = 100`) and calling `POST /api/users/logout` purged the expired row while keeping active future-expiring revocations intact.

---

## 4. Authentication & Authorization Changes

- **Clinical Access Policy (`authorize_patient_clinical_access`):**
  - **Patient:** May access only their own `user_id` (`403` on other patients).
  - **Doctor:** Requires `verification_status='approved'`, `assignment_status='approved'`, and `consent_status='approved'` (`403` if pending, unassigned, rejected, or revoked).
  - **Admin:** Explicitly denied (`403 Forbidden`) from reading patient clinical records or prediction history.
  - **Unauthenticated / Inactive / Revoked:** Rejected with `401 Unauthorized` (or `403` for inactive user checks).
- **Fail-Closed Revocation:** `decode_access_token` verifies HMAC-SHA256 signature, `exp` timestamp, and `revoked_tokens` lookup; any exception or DB lookup failure returns `None` -> `401 Unauthorized`.

---

## 5. Genuine Backend Restart Verification Evidence

1. Issued two valid Bearer tokens (`t_active`, `t_revoked`) prior to restart.
2. Logged out `t_revoked` via `POST /api/users/logout` (`200`) and confirmed `jti` stored in `revoked_tokens`.
3. Completely terminated the running `uvicorn` daemon (`task-1723`) and started a fresh `uvicorn` process (`task-1749`, `GET /api/health` -> `200`).
4. Sent both pre-restart tokens to `GET /api/prediction/history/{uid}`:
   - `t_active`: HTTP `200` (signature and `AUTH_SECRET_KEY` valid across restart)
   - `t_revoked`: HTTP `401` (persistent revocation enforced after restart)
5. Logged out `t_active` via `POST /api/users/logout` (`200`), confirmed synthetic expired row (`expires_at=100`) was purged (`expired_cleaned: True`), and confirmed `t_active` then returned HTTP `401`.

---

## 6. Individual E2E Test Counts & Exit Codes

| Suite | Exit Code | Passed | Failed | Skipped |
|---|---:|---:|---:|---:|
| `test_security_hardening_e2e.py` | `0` | `6` | `0` | `0` |
| `test_doctor_admin_portals_e2e.py` | `0` | `12` | `0` | `0` |
| `test_smart_hospital_finder_e2e.py` | `0` | `6` | `0` | `0` |
| `test_ml_comparison_e2e.py` | `0` | `5` | `0` | `0` |
| `test_chatbot_e2e.py` | `0` | `6` | `0` | `0` |
| `test_new_lifecycle_e2e.py` | `0` | `15` | `0` | `0` |

**Regression Coverage:** All six E2E suites passed (`50/50` checkpoints, exit code `0` across every suite), covering RAG chatbot (`test_chatbot_e2e.py`), production ML prediction models & lifecycle (`test_new_lifecycle_e2e.py`), ML comparison & experiment history (`test_ml_comparison_e2e.py`), Smart Hospital Finder (`test_smart_hospital_finder_e2e.py`), Doctor/Admin portals & consent/audit logs (`test_doctor_admin_portals_e2e.py`), and legacy endpoint security + persistent revocation (`test_security_hardening_e2e.py`).

---

## 7. Remaining Limitations

1. **Token TTL Without Refresh Rotation:** Access tokens use a fixed TTL (`TOKEN_TTL_SECONDS`) without silent refresh-token rotation; users re-authenticate on expiry.
2. **Bootstrap Admin Account:** No default hardcoded admin account is seeded; administrators must be provisioned via `scripts/bootstrap_admin.py` using `ADMIN_BOOTSTRAP_EMAIL` and `ADMIN_BOOTSTRAP_PASSWORD`.

---

## 8. Backup Location & Recovery Instructions

- **Pre-Task 4.1 Backup:** `D:\python_ml_project\backups\pre_task4_1_backup_20261126_000245` (contains `backend/` and `database/` snapshots).
- **Pre-Task 4 User Snapshot:** `D:\python_ml_project\backups\pre_task4_backup_20261125_233940\users_snapshot.json`.
- **Recovery:**
  1. Stop FastAPI and Streamlit processes.
  2. Restore `backend/` and `database/` files from `D:\python_ml_project\backups\pre_task4_1_backup_20261126_000245` if reverting code changes.
  3. Re-run `.\venv\Scripts\python.exe database/migrate_rbac_portals.py` to ensure schema alignment without dropping existing user data.
