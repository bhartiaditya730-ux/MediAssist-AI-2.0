# Screen-by-Screen QA, Login Bug Fix & Demo Setup Report

**Project:** AI-Based Healthcare Assistance and Disease Prediction System (`D:\python_ml_project`)  
**Backup Created:** `backups/pre_qa_backup_20261125_190640`  
**Live Services Verified:** FastAPI (`http://127.0.0.1:8000`, `200 OK`), Streamlit (`http://localhost:8501`, `200 OK`), MySQL (`healthcare_db`, port `3307`).

---

## 1. Login & Invalid Email Root-Cause Fix

### Root Causes Found
1. **Unnormalized Email Spaces/Case in Pydantic & Routes:** `UserRegister` and `UserLogin` in `backend/models.py` did not strip/lowercase `email` before `EmailStr` validation, causing leading/trailing spaces to fail with `422` before reaching `backend/routes/users.py`.
2. **Inconsistent Frontend Validation & Error Parsing:** `frontend/pages/login.py` and `register.py` only checked `"@" not in email`, and `api_post` did not format Pydantic `422` list `detail` payloads into readable strings.
3. **Ambiguous 401 Response:** `backend/routes/users.py` returned the same `401` message for both unregistered accounts and incorrect passwords.

### Fixes Applied
- Added `@field_validator("email", mode="before")` (`v.strip().lower()`) to `UserRegister` and `UserLogin` in `backend/models.py`.
- Normalized `email` with `strip().lower()` and `LOWER(email) = %s` in `backend/routes/users.py`, returning `404` (`No account found with this email address.`) for missing accounts and `401` (`Incorrect password. Please try again.`) for wrong passwords without exposing password hashes or database internals.
- Added shared `normalize_email()`, `is_valid_email()`, and `_extract_error_detail()` in `frontend/components/api_client.py` and updated `frontend/pages/login.py` and `frontend/pages/register.py` to show distinct messages for empty fields, invalid email format, missing account, incorrect password, duplicate email, and backend connection failure.
- Fixed guest `st.page_link` fallback (`safe_page_link`) in `frontend/pages/dashboard.py` and updated hospital search placeholder in `frontend/pages/hospitals.py` (`New York` / `Downtown` / `10001`) to match seeded MySQL demo records.

---

## 2. Login & Registration Test Results (11/11 Passed)

| Scenario | Result |
|---|---|
| Correct email and password | **PASS** (Session `user_id` set) |
| Incorrect password | **PASS** (Clear `Incorrect password` error) |
| Unregistered email | **PASS** (`Account not found` error) |
| Invalid email format | **PASS** (Validation message) |
| Empty email | **PASS** (`Email address is required`) |
| Empty password | **PASS** (`Password is required`) |
| Email with uppercase letters | **PASS** (Normalized & logged in) |
| Email with leading/trailing spaces | **PASS** (Trimmed & logged in) |
| Duplicate registration | **PASS** (Rejected with clear error) |
| Logout | **PASS** (`user_id` cleared from session) |
| Protected pages without login | **PASS** (`dashboard.py`, `disease_prediction.py`, `health_information.py` block unauthenticated access) |

---

## 3. Screen-by-Screen Verification (Screens 1–12)

| Screen | Result | Verified Scope |
|---|---|---|
| 1. Home / Landing (`app.py`, `home.py`) | **PASS** | Live KPIs, Quick Actions, Plotly evaluation chart, active/pending badges, wellness highlights |
| 2. Registration (`register.py`) | **PASS** | Normalized email registration, duplicate check, MySQL persistence |
| 3. Login (`login.py`) | **PASS** | All 11 auth scenarios, logout, protected-route gating |
| 4, 11, 12. Dashboard / Profile / Prediction History (`dashboard.py`) | **PASS** | Live MySQL profile, records, Plotly charts, `st.dataframe`, CSV export |
| 5. Disease Prediction (`disease_prediction.py`) | **PASS** | All 6 active ML forms (`Heart Combined`, `Heart Cleveland`, `PIMA Diabetes`, `Liver ILPD`, `Kidney CKD`, `NHANES`) executed & persisted (`6/6` in MySQL); pending modules disabled |
| 6. Health Information (`health_information.py`) | **PASS** | Form submission & MySQL persistence verified |
| 7. Medicine Information (`medicine_information.py`) | **PASS** | Database listing & empty search result handled |
| 8. Health Precautions (`precautions.py`) | **PASS** | Category/keyword filtering & empty state handled |
| 9. Wellness Guidance (`wellness.py`) | **PASS** | Category/keyword filtering & empty state handled |
| 10. Hospitals (`hospitals.py`) | **PASS** | City search returned `DEMO DATA` hospital cards |

---

## 4. Safe Demonstration Account Setup

- Created dedicated demo account via `/api/users/register` (`bcrypt` hashed):
  - **Name:** `Demo User`
  - **Email:** `demo.healthcare@example.com`
  - **User ID:** `22`
- Seeded fictional demo health record (`[DEMO DATA]`) and 3 sample screening predictions (`heart_disease`, `diabetes`, `nhanes_cardiometabolic`) for `Demo User` without modifying any existing personal user account.
- Stored credentials and walkthrough steps in git-ignored `DEMO_CREDENTIALS.local.md` (added to `.gitignore`).

---

## 5. Automated vs. Actual Real-Browser Test Status

| Test Category | Status | Details |
|---|---|---|
| **Automated Login & Registration (`AppTest` + Live FastAPI/MySQL)** | **PASS (11/11)** | Verified valid login, wrong password, missing account, invalid email format, empty fields, uppercase/space normalization, duplicate registration, logout, and protected-page gating. |
| **Automated Screen-by-Screen (`AppTest` + Live FastAPI/MySQL)** | **PASS (12/12)** | Verified all 12 screens, all 6 active ML forms + MySQL persistence, empty search states, and live dashboard tables/charts. |
| **Full-Stack E2E Suite (`test_new_lifecycle_e2e.py`)** | **PASS (15/15)** | Verified datasets, model registry, FastAPI/Streamlit `200`, auth, all 6 ML predictions, `503` pending guards, `422`/`404` validation, MySQL persistence, and reference modules. |
| **Actual Real-Browser Testing (Chrome DevTools)** | **NOT RUN (BLOCKED)** | Chrome remote debugging was unavailable (`Could not find DevToolsActivePort for chrome at C:\Users\Aditya\AppData\Local\Google\Chrome\User Data\DevToolsActivePort`, `ENOENT`). Not marked as passed. |

---

## 6. Manual Browser Testing Procedure (`http://localhost:8501`)

1. Open Google Chrome and navigate to `http://localhost:8501`.
2. **Guest & Auth Checks:**
   - Verify the **MediAssist AI** branding, sidebar navigation, KPI cards, Plotly *Verified Model Evaluation Metrics* chart, and `PENDING DATASET` badges on Obesity & Blood Cell Cancer.
   - Open **Patient Profile**, **Health Information**, and **Disease Prediction** while logged out and confirm access is blocked with a Sign In prompt.
   - Go to **Login**, test an invalid email, empty fields, wrong password, and unregistered email to verify distinct error messages.
3. **Demo Account Sign-In:**
   - Sign in using the credentials in `DEMO_CREDENTIALS.local.md` (`demo.healthcare@example.com`).
   - Verify the sidebar displays `Demo User (#22)` and the **Home Dashboard** updates KPIs from MySQL.
4. **Screen-by-Screen & ML Screening Checks:**
   - Open **Patient Profile / Dashboard**: verify `[DEMO DATA]` in Health Information and sample records in **Prediction History & Analytics** (charts, date/outcome filters, CSV download).
   - Open **Disease Prediction**: submit one screening on each of the 6 active modules (`Heart Combined`, `Heart Cleveland`, `Diabetes (PIMA)`, `Liver Disease`, `Kidney Disease`, `NHANES Cardiometabolic`), verify the result card, probability explanation, medical disclaimer, and confirm the new records appear under **Prediction History**. Confirm **Pending Modules** remain disabled.
   - Browse **Medicine Information** (open `View Details` dialog), **Precautions**, **Wellness Guidance**, and **Hospital Finder** (search `New York` and verify `DEMO DATA` badges).
5. **Responsiveness & Logout:**
   - Open Chrome DevTools (`F12` $\rightarrow$ Toggle Device Toolbar) and check desktop (`1440px`) and mobile (`390px`) widths for zero horizontal overflow or overlapping cards.
   - Click **Logout** in the sidebar and confirm the session clears.
   - Optionally save screenshots of major screens in `D:\python_ml_project\qa_screenshots\`.

