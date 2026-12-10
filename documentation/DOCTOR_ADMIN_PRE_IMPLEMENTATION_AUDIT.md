# Doctor & Admin Portals — Pre-Implementation Security & Architecture Audit (Phase 1)

**Project:** MediAssist AI (`D:\python_ml_project`)  
**Database:** MySQL 8.0 (`healthcare_db`, port `3307`)  
**Status:** Phase 1 Audit Complete — No database schema modifications or admin accounts created yet.

---

## 1. Inspected Existing Architecture

### A. Authentication & Password Hashing
- **Registration (`POST /api/users/register`, `backend/routes/users.py`):** Validates `UserRegister` (`name`, `email` normalized via `strip().lower()`, `password`), checks `LOWER(email) = %s`, hashes password with `bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())` (`backend/services/auth.py`), and inserts into `users`.
- **Login (`POST /api/users/login`):** Queries `users` by normalized email, verifies `bcrypt.checkpw`, and returns `{"user_id", "name", "email"}`.
- **Session / Token State:** Currently **no JWT or signed Bearer token** is issued on login (`PyJWT` is not installed; `itsdangerous` and Python `hmac`/`hashlib` are available). Streamlit stores `st.session_state.user_id` and `st.session_state.user_name`.

### B. Database Schema & Foreign Keys (`14` Existing Tables, `7` Users)
- **`users` columns:** `user_id` (PK), `name`, `email` (UNI), `password_hash`, `created_at`, `updated_at`. Currently lacks `role` and `is_active`.
- **Verified Foreign Keys (`9`):**
  - `health_records.user_id` $\rightarrow$ `users.user_id`
  - `patient_profiles.user_id` $\rightarrow$ `users.user_id`
  - `prediction_history.user_id` $\rightarrow$ `users.user_id`
  - `chat_sessions.user_id` $\rightarrow$ `users.user_id`
  - `chat_messages.session_id` $\rightarrow$ `chat_sessions.session_id` & `chat_messages.user_id` $\rightarrow$ `users.user_id`
  - `ml_experiments.user_id` $\rightarrow$ `users.user_id`
  - `ml_experiment_metrics.experiment_id` $\rightarrow$ `ml_experiments.experiment_id`
  - `ml_experiment_parameters.experiment_id` $\rightarrow$ `ml_experiments.experiment_id`

### C. API & Database Error Handling
- `backend/database.py` uses `mysql.connector` pooling (`pool_size=5`) with parameterized `%s` queries across routes; `execute_query` logs errors and returns `[]` on SQL failure.
- FastAPI returns structured `400`/`401`/`404`/`422`/`503` responses without exposing `password_hash`.

---

## 2. Identified Security Gaps

1. **Missing Role & Account-Status Enforcement:** `users` has no `role` (`patient`, `doctor`, `admin`) or `is_active` column, so deactivated accounts or role-based permissions cannot be enforced.
2. **IDOR / Unauthenticated User-ID Trust:** Endpoints such as `GET /api/users/{user_id}`, `GET /api/health/records/{user_id}`, `GET /api/prediction/history/{user_id}`, and `POST /api/chatbot/chat` accept `user_id` in the path/body without verifying a cryptographic session token, allowing caller-supplied `user_id` spoofing unless paired with signed Bearer authentication.
3. **Missing Consent & Approval Tables:** No `doctor_profiles`, `doctor_patient_assignments`, `consultation_notes`, or `audit_logs` tables exist yet.
4. **No Centralized RBAC Dependency:** No `rbac_service.py` exists to enforce role, doctor-approval (`approved`), active-assignment, and patient-consent checks on every backend route.

---

## 3. Safe Migration & Implementation Plan (Recommended Approach)

1. **Database Backup:** Snapshot `healthcare_db` before any DDL changes.
2. **Idempotent Schema Migration (`database/migrate_rbac_portals.py`):**
   - `ALTER TABLE users`: safely add `role ENUM('patient','doctor','admin') NOT NULL DEFAULT 'patient'` and `is_active TINYINT(1) NOT NULL DEFAULT 1` (preserving all 7 existing users as `patient` and keeping all `password_hash` values intact).
   - Create `doctor_profiles`, `doctor_patient_assignments`, `consultation_notes`, and `audit_logs` with foreign keys and indexes.
3. **Backward-Compatible Signed Bearer Auth + RBAC (`backend/services/rbac_service.py`):**
   - Issue an HMAC-SHA256 signed token (`AUTH_SECRET_KEY` from `.env` with ephemeral per-process fallback if unset) in `POST /api/users/login` alongside existing `user_id`, `name`, `email`, `role`, `is_active` fields so existing tests remain 100% compatible while all new Doctor, Patient-Consent, and Admin endpoints strictly require `Authorization: Bearer <token>` + backend RBAC + ownership/consent checks.
4. **Controlled One-Time Admin Bootstrap (`scripts/bootstrap_admin.py`):**
   - Reads `ADMIN_BOOTSTRAP_EMAIL` / `ADMIN_BOOTSTRAP_PASSWORD` (or secure interactive prompt) from environment without hardcoding credentials or logging secrets.
