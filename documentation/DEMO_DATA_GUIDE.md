# MediAssist AI – Fictional Demo Data Guide (`DEMO_DATA_GUIDE.md`)

**Script:** `scripts/seed_demo_data.py`  
**Purpose:** Populates realistic, clearly labeled fictional Pune demonstration accounts through the real FastAPI workflows (authentication, admin doctor approval, patient consent, ML prediction, and RAG chatbot) without modifying any existing real user accounts.

---

## 1. Fictional Demo Personas (`*.demo@example.com`)

| Role | Name | Email | Details |
|---|---|---|---|
| Patient 1 | Aarav Sharma (Demo) | `aarav.sharma.demo@example.com` | Age 24, Male, Pune — Diabetes screening + approved consent with Dr. Neha Kulkarni + consultation note + chatbot session |
| Patient 2 | Priya Deshmukh (Demo) | `priya.deshmukh.demo@example.com` | Age 28, Female, Pune — Heart screening + pending consent request from Dr. Rahul Patil + chatbot session |
| Doctor 1 | Dr. Neha Kulkarni (Demo) | `neha.kulkarni.demo@example.com` | General Physician, Pune (Admin-approved via `/api/admin/doctors/{id}/approve`) |
| Doctor 2 | Dr. Rahul Patil (Demo) | `rahul.patil.demo@example.com` | Cardiologist, Pune (Admin-approved via `/api/admin/doctors/{id}/approve`) |
| Demo Admin | Demo Admin (Fictional) | `admin.demo@example.com` | Used solely for approving the two fictional demo doctors |

*(Default password for demo accounts can be overridden via `DEMO_USER_PASSWORD` / `DEMO_ADMIN_PASSWORD` environment variables; credentials are never printed to logs.)*

---

## 2. Running the Seeder (Idempotent)

```powershell
cd D:\python_ml_project
.\venv\Scripts\python.exe scripts/seed_demo_data.py
```

Running the script multiple times will **not** create duplicate users, health records, predictions, assignments, consultations, or chatbot sessions.

---

## 3. Safe Cleanup Procedure (Explicit Opt-In Only)

To remove **only** the dedicated `*.demo@example.com` accounts and their owned rows (leaving all 7 original accounts and real data untouched):

```powershell
.\venv\Scripts\python.exe scripts/seed_demo_data.py --cleanup-demo --confirm
```
