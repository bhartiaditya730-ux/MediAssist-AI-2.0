# Faculty Demonstration Checklist & Walkthrough Guide

**Project:** AI-Based Healthcare Assistance and Disease Prediction System (`D:\python_ml_project`)  
**Demo Account:** `demo.healthcare@example.com` (see `DEMO_CREDENTIALS.local.md` for password)  
**Browser Testing Status:** **BLOCKED** (Automated Chrome DevTools unavailable — manual browser walkthrough required below).

---

## 1. Pre-Demonstration Readiness Checklist

- [ ] **FastAPI Backend Running:** `http://127.0.0.1:8000/api/docs` loads Swagger UI (`200 OK`).
- [ ] **Streamlit Frontend Running:** `http://localhost:8501` loads the **MediAssist AI** Home Dashboard (`200 OK`).
- [ ] **MySQL Database Active:** `healthcare_db` on port `3307` contains all 9 tables.
- [ ] **Screenshot Folder Ready:** `D:\python_ml_project\qa_screenshots\` exists for saving demonstration captures.

---

## 2. Recommended Live Demonstration Sequence

### Step 1: Home / Landing Page (`http://localhost:8501`)
- Show the **MediAssist AI** branding, sidebar navigation, **Active ML Models** KPI, **Verified Model Evaluation Metrics** Plotly chart, **Disease Prediction Modules** (`ACTIVE` vs `PENDING DATASET`), and **Medical Disclaimer**.
- Click a protected page (**Patient Profile**, **Health Information**, or **Disease Prediction**) while logged out to show that authentication is enforced.

### Step 2: Registration (`Register` Page)
- Optionally demonstrate creating a new student/test account (e.g., `eval.student@example.com`), showing email normalization, password confirmation, and duplicate-email rejection.

### Step 3: Login (`Login` Page)
- First demonstrate error handling (e.g., invalid email format or wrong password).
- Then sign in with the Demo Account (`demo.healthcare@example.com`, password in `DEMO_CREDENTIALS.local.md`).
- Confirm the sidebar updates to **Signed In Patient: Demo User (#22)**.

### Step 4: Home Dashboard & Patient Dashboard (`Patient Profile`)
- Return to **Home Dashboard** to show live MySQL-backed KPIs (**Health Records**, **Total Predictions**, **Latest Assessment**) and **Screening Probability Trend**.
- Open **Patient Profile**: show the profile card, `[DEMO DATA]` record under **Health Information**, and **Prediction History & Analytics** (Plotly charts, date/outcome filters, CSV download).

### Step 5: Health Information Intake (`Health Information` Page)
- Submit a sample health intake record (e.g., Age `45`, Gender `Male`, Symptom `Fatigue`, Duration `1-3 days`, Severity `Moderate`) and confirm it saves to MySQL and appears in **Patient Profile**.

### Step 6: Disease Prediction — All 6 Active ML Modules (`Disease Prediction` Page)

> [!IMPORTANT]
> **Demonstration Inputs Only — Not Medical Recommendations:** The sample values below are realistic synthetic inputs matching each dataset's feature schema solely for demonstrating software and ML pipeline execution.

1. **Heart Disease — Combined Multi-Cohort (`SVM (RBF)`)**
   - Select `Combined Multi-Cohort (918 unique patients)`.
   - Sample inputs: `age=54`, `sex=Male`, `cp=2`, `trestbps=132`, `chol=228`, `fbs=0`, `restecg=1`, `thalach=152`, `exang=0`, `oldpeak=1.1`, `slope=2`, `ca=0`, `thal=3`.
   - Click **Run Heart Disease Screening** $\rightarrow$ verify result card, probability, and disclaimer.

2. **Heart Disease — Cleveland Cohort (`SVM (RBF)`)**
   - Switch radio to `Cleveland Cohort (303 patients)`.
   - Sample inputs: `age=60`, `sex=Male`, `cp=4`, `trestbps=145`, `chol=282`, `fbs=0`, `restecg=2`, `thalach=132`, `exang=1`, `oldpeak=2.4`, `slope=2`, `ca=2`, `thal=7`.
   - Click **Run Heart Disease Screening** $\rightarrow$ verify result card.

3. **Diabetes — PIMA Dataset (`Logistic Regression`)**
   - Open **Diabetes (PIMA)** tab.
   - Sample inputs: `Glucose=148`, `Insulin=130`, `DiabetesPedigreeFunction=0.62`, `Age=45`, `Pregnancies=2`, `BMI=33.6`, `BloodPressure=72`, `SkinThickness=35`.
   - Click **Run PIMA Diabetes Screening** $\rightarrow$ verify result card.

4. **Liver Disease — ILPD (`Random Forest (Balanced)`)**
   - Open **Liver Disease** tab.
   - Sample inputs: `age=48`, `gender=Male`, `tot_bilirubin=2.4`, `direct_bilirubin=1.1`, `alkphos=290`, `sgpt=68`, `sgot=85`, `tot_proteins=6.4`, `albumin=3.0`, `ag_ratio=0.88`.
   - Click **Run Liver Disease Screening** $\rightarrow$ verify result card.

5. **Kidney Disease — CKD (`SVM (RBF)`)**
   - Open **Kidney Disease** tab (point out the `new_model.csv` pre-imputation caveat banner).
   - Sample inputs: `Bp=80`, `Sg=1.020`, `Al=0`, `Su=0`, `Rbc=1`, `Bu=32`, `Sc=1.0`, `Sod=139`, `Pot=4.4`, `Hemo=14.2`, `Wbcc=7600`, `Rbcc=5.1`, `Htn=0`.
   - Click **Run Kidney Disease Screening** $\rightarrow$ verify result card.

6. **NHANES 2013–2014 Cardiometabolic (`Random Forest (Balanced)`)**
   - Open **NHANES Cardiometabolic** tab.
   - Sample inputs: `RIDAGEYR=52`, `gender=Male`, `BMXBMI=31.2`, `BMXWAIST=104.0`, `BPXSY1=138`, `BPXDI1=86`, `LBXTC=218`, `LBDHDD=42`.
   - Click **Run NHANES Cardiometabolic Screening** $\rightarrow$ verify result card.

7. **Pending Modules Tab**
   - Open **Pending Modules** to show `Obesity Level Classification` and `Blood Cell Cancer Detection` are honestly marked `PENDING DATASET` and disabled.

### Step 7: Prediction History & MySQL Verification
- Open the **Prediction History** tab (inside **Disease Prediction** or **Patient Profile**) and click **Refresh** to confirm all newly submitted screenings appear with timestamps and model names.
- **Verify directly in MySQL (optional for examiner):**
  ```sql
  SELECT history_id, user_id, predicted_disease, confidence, model_version, created_at
  FROM healthcare_db.prediction_history
  WHERE user_id = 22
  ORDER BY created_at DESC
  LIMIT 10;
  ```

### Step 8: Knowledge & Directory Modules
- **Medicine Information:** Browse medicines, filter by purpose, click **View Details** to open the `st.dialog()` modal, and highlight the educational/no-prescription disclaimer.
- **Precautions & Wellness Guidance:** Test category filters and keyword search.
- **Hospital Finder:** Search `New York` (or `Los Angeles` / `Chicago`) and point out the `DEMO DATA` badges and emergency notice.

### Step 9: Logout
- Click **Logout** in the sidebar and confirm the session clears back to Guest Mode.
