# Role-Based Access Control (RBAC) & Consent Architecture Guide

## 1. Roles & Privileges

| Role | Registration Path | Default Status | Core Capabilities |
|---|---|---|---|
| `patient` | Public `POST /api/users/register` | Active (`is_active=1`) | Own profile, health records, AI predictions, RAG chatbot, Smart Hospital Finder, approve/reject/revoke doctor consent, view own doctor consultations |
| `doctor` | `POST /api/doctor/register` | `verification_status='pending'` | Profile management; once `approved` by Admin: request patient assignments, view consented patient records, write/update doctor-authored consultation notes |
| `admin` | Controlled `scripts/bootstrap_admin.py` only | Active (`is_active=1`) | User activation/deactivation, doctor approval/rejection/suspension, hospital curation, chatbot knowledge management, ML governance decisions, read-only audit logs |

---

## 2. Consent & Clinical Access Workflow

1. Doctor submits an assignment request for a patient (`POST /api/doctor/assignments`).
2. Both `assignment_status` and `consent_status` start as `pending` — **no clinical access is granted yet**.
3. Patient reviews the doctor's credentials in **My Doctor Requests** (`frontend/pages/patient_doctor_requests.py`) and clicks **Approve** or **Reject**.
4. Only when `verification_status='approved'` AND `assignment_status='approved'` AND `consent_status='approved'` can the doctor read `GET /api/doctor/patients/{patient_id}/records` or create consultation notes.
5. Patient can click **Revoke Consent** (`POST /api/patient/consent/{assignment_id}/revoke`) at any time, immediately blocking all subsequent doctor access (`403 Forbidden`).

---

## 3. Admin Bootstrap Command

```powershell
$env:ADMIN_BOOTSTRAP_EMAIL="admin@example.com"
$env:ADMIN_BOOTSTRAP_PASSWORD="YourStrongPasswordHere"
.\venv\Scripts\python.exe scripts/bootstrap_admin.py
```

---

## 4. Legacy Clinical Endpoints & Persistent Token Revocation (Task 4.1)

- **Strict Authentication on Legacy Clinical Routes:**
  - `GET /api/health/records/{user_id}` and `GET /api/prediction/history/{user_id}` require a valid `Authorization: Bearer <token>` header and enforce `authorize_patient_clinical_access` (`401` when unauthenticated or revoked, `403` when unauthorized).
  - `POST /api/health/save` and `POST /api/prediction/predict` require an authenticated `patient` role (`require_roles("patient")`) and matching `user_id` ownership.
  - **Authorization Matrix for Clinical Records:**
    - `patient`: allowed only when `current_user["user_id"] == target_patient_id`.
    - `doctor`: allowed only when `verification_status='approved'` AND `assignment_status='approved'` AND `consent_status='approved'`.
    - `admin`: explicitly denied (`403 Forbidden`) from reading patient clinical records or prediction history (admins manage governance, users, hospitals, and audit logs only).
- **Persistent Token Revocation (`revoked_tokens`):**
  - `POST /api/users/logout` records the token `jti` and `expires_at` into the MySQL `revoked_tokens` table and purges rows where `expires_at < now`.
  - `decode_access_token` verifies HMAC-SHA256 signature (`AUTH_SECRET_KEY`), expiration (`exp`), and checks `revoked_tokens` on every request; database lookup failures fail closed (`401`).
