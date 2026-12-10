# System Architecture & Diagram Documentation

**Project Title:** AI-Based Healthcare Assistance and Disease Prediction System  
**Academic Level:** Second-Year B.Tech Artificial Intelligence and Machine Learning  
**Standard Notation:** Mermaid GFM (Editable Markdown Diagrams)  

---

## 1. Overall System Architecture Diagram

```mermaid
graph TB
    subgraph Client_Tier ["Presentation Tier (Streamlit)"]
        Browser["User Web Browser"]
        StreamlitApp["Streamlit Frontend App (Port 8501)"]
        AuthPages["Auth Pages (Register / Login)"]
        HealthPage["Health Information Logging"]
        PredPage["Disease Prediction (5 Active + Pending + History)"]
        DashboardPage["Personal Health Dashboard & Plotly Analytics"]
        RefPages["Reference Library (Medicines, Precautions, Wellness, Hospitals)"]
    end

    subgraph Gateway_Tier ["Application & Gateway Tier (FastAPI + Uvicorn)"]
        FastAPIApp["FastAPI REST API Engine (Port 8000)"]
        PydanticVal["Pydantic Schema Validation"]
        RouterAuth["Router: /api/users"]
        RouterHealth["Router: /api/health"]
        RouterPred["Router: /api/prediction"]
        RouterRef["Routers: /api/medicines, /precautions, /wellness, /hospitals"]
    end

    subgraph Service_Tier ["Service & Inference Tier"]
        AuthServ["Auth Service (Bcrypt)"]
        PredServ["Prediction Service & Registry Dispatcher"]
        
        subgraph Model_Pipelines ["Trained ML Pipelines (models/*/model.joblib)"]
            HeartComb["SVM RBF (Heart Combined)"]
            HeartClev["SVM RBF (Heart Cleveland)"]
            PimaLR["Logistic Regression (PIMA Diabetes)"]
            LiverRF["Random Forest (ILPD Liver)"]
            KidneySVM["SVM RBF (Kidney CKD)"]
            NhanesRF["Random Forest (NHANES Cardiometabolic)"]
        end
    end

    subgraph Data_Tier ["Persistence Tier (MySQL 8.0)"]
        ConnPool["MySQL Connection Pool (Port 3307)"]
        DB["healthcare_db Schema"]
        T_Users[("users")]
        T_Health[("health_records")]
        T_Pred[("prediction_history")]
        T_Ref[("educational_tables (5)")]
    end

    %% Tiers Communication
    Browser -->|HTTP Requests| StreamlitApp
    StreamlitApp --> AuthPages & HealthPage & PredPage & DashboardPage & RefPages
    
    AuthPages -->|POST /api/users/login| FastAPIApp
    HealthPage -->|POST /api/health/save| FastAPIApp
    PredPage -->|POST /api/prediction/predict| FastAPIApp
    DashboardPage -->|GET /api/health/records/{id}| FastAPIApp
    RefPages -->|GET /api/.../search| FastAPIApp

    FastAPIApp --> PydanticVal
    PydanticVal --> RouterAuth & RouterHealth & RouterPred & RouterRef

    RouterAuth --> AuthServ
    RouterPred --> PredServ
    PredServ --> HeartComb & HeartClev & PimaLR & LiverRF & KidneySVM & NhanesRF

    RouterAuth & RouterHealth & RouterPred & RouterRef --> ConnPool
    ConnPool --> DB
    DB --> T_Users & T_Health & T_Pred & T_Ref
```

---

## 2. Data Flow Diagram Level 0 (Context Level DFD)

```mermaid
flowchart TD
    Patient(["Patient / User"])
    System["AI-Based Healthcare Assistance and Disease Prediction System"]
    Doctor(["Medical Practitioner / Hospital Reference"])

    Patient -->|"1. Registration & Login Credentials"| System
    Patient -->|"2. Biometric Parameters & Symptoms"| System
    Patient -->|"3. Educational Queries (Medicines, Wellness)"| System

    System -->|"4. Authentication Token & Session"| Patient
    System -->|"5. Disease Risk Probability & Lifestyle Recommendations"| Patient
    System -->|"6. Historical Health Records & Prediction Logs"| Patient
    System -->|"7. Hospital Locations & Specialties Directory"| Patient

    System -.->|"Referral Guidance (Educational)"| Doctor
```

---

## 3. Data Flow Diagram Level 1 (Subsystems DFD)

```mermaid
flowchart TD
    Patient(["Patient / User"])
    
    subgraph Subsystems ["System Core Processes"]
        P1["1.0 User Authentication & Profile Management"]
        P2["2.0 Health Metrics Logging"]
        P3["3.0 Feature Validation & Preprocessing"]
        P4["4.0 ML Disease Risk Prediction"]
        P5["5.0 Educational Reference Retrieval"]
    end

    subgraph DataStores ["Data Stores"]
        D1[("D1: users & patient_profiles")]
        D2[("D2: health_records")]
        D3[("D3: prediction_history")]
        D4[("D4: educational_tables")]
        D5[("D5: ML Model Weights (.joblib)")]
    end

    Patient -->|Credentials| P1
    P1 -->|Store Credentials / Hashes| D1
    P1 -->|Session Confirmation| Patient

    Patient -->|Symptoms & Vitals| P2
    P2 -->|Save Health Records| D2
    P2 -->|Confirmation| Patient

    Patient -->|Prediction Request| P3
    P3 -->|Validated Features| P4
    D5 -->|Model Pipelines| P4
    P4 -->|Log Result| D3
    P4 -->|Risk Tier & Clinical Advice| Patient

    Patient -->|Search Keywords| P5
    D4 -->|Query Results| P5
    P5 -->|Articles, Drugs, Hospitals| Patient
```

---

## 4. Use Case Diagram

```mermaid
flowchart LR
    Patient(["Patient"])
    Admin(["System Evaluator / Admin"])

    subgraph SystemBoundary ["Healthcare System Use Cases"]
        UC1(["Register New Account"])
        UC2(["Login & Authenticate"])
        UC3(["Log Health Record & Symptoms"])
        UC4(["Run Clinical Diabetes Screening"])
        UC5(["Run PIMA Benchmark Screening"])
        UC6(["Check Respiratory Symptoms"])
        UC7(["Estimate Healthcare Insurance Expenses"])
        UC8(["View Prediction History"])
        UC9(["Search Medicine Information"])
        UC10(["View Wellness & Lifestyle Tips"])
        UC11(["Find Nearby Hospitals"])
        UC12(["Monitor Model Status & Health API"])
    end

    Patient --> UC1
    Patient --> UC2
    Patient --> UC3
    Patient --> UC4
    Patient --> UC5
    Patient --> UC6
    Patient --> UC7
    Patient --> UC8
    Patient --> UC9
    Patient --> UC10
    Patient --> UC11

    Admin --> UC2
    Admin --> UC8
    Admin --> UC12
```

---

## 5. Activity Diagram: Patient Disease Screening Workflow

```mermaid
stateDiagram-v2
    [*] --> CheckAuthentication
    CheckAuthentication --> DisplayLoginPage: Session Inactive
    DisplayLoginPage --> AuthenticateUser: Submit Credentials
    AuthenticateUser --> CheckAuthentication
    
    CheckAuthentication --> DisplayPredictionTabs: Session Active
    
    state DisplayPredictionTabs {
        [*] --> SelectCategory
        SelectCategory --> EnterClinicalDiabetes: Clinical 100k Tab
        SelectCategory --> EnterPimaMarkers: PIMA Benchmark Tab
        SelectCategory --> SelectLungSymptoms: Respiratory Tab
        SelectCategory --> EnterInsuranceParams: Insurance Tab
    }

    DisplayPredictionTabs --> ValidateParameters: Click Predict
    
    state ValidateParameters {
        [*] --> CheckRequiredFields
        CheckRequiredFields --> ReturnValidationError: Missing / Null Fields
        CheckRequiredFields --> CheckBiometricBounds: All Present
        CheckBiometricBounds --> ReturnValidationError: Out of Bounds
        CheckBiometricBounds --> ConstructDataMatrix: Valid
    }

    ReturnValidationError --> DisplayErrorMessage: HTTP 422
    DisplayErrorMessage --> DisplayPredictionTabs

    ConstructDataMatrix --> ExecutePipelineInference: Send to FastAPI
    ExecutePipelineInference --> CalculateProbabilityScore
    CalculateProbabilityScore --> ClassifyRiskTier: Low / Moderate / High
    ClassifyRiskTier --> PersistInDatabase: INSERT INTO prediction_history
    PersistInDatabase --> RenderResultsOnUI: Display Risk, Confidence & Disclaimers
    RenderResultsOnUI --> [*]
```

---

## 6. Sequence Diagram: Prediction Processing Lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor Patient as Patient (Browser)
    participant Streamlit as Streamlit Frontend (Port 8501)
    participant FastAPI as FastAPI Backend (Port 8000)
    participant PredService as Prediction Service
    participant Model as HistGradientBoosting Pipeline
    participant MySQL as MySQL Database (Port 3307)

    Patient->>Streamlit: Enters Biometrics (HbA1c=7.2%, Glucose=175 mg/dL, BMI=31.2)
    Patient->>Streamlit: Clicks "Run Clinical Diabetes Screening"
    Streamlit->>FastAPI: POST /api/prediction/predict (JSON Payload)
    
    FastAPI->>MySQL: SELECT user_id FROM users WHERE user_id = ?
    MySQL-->>FastAPI: User record verified (ID=7)
    
    FastAPI->>PredService: route_prediction(payload)
    PredService->>PredService: validate_fields_present() & check clinical bounds
    PredService->>Model: predict(input_df) & predict_proba(input_df)
    Model-->>PredService: prediction=1, proba=[0.0002, 0.9998]
    
    PredService-->>FastAPI: Result (Risk: High, Prob: 99.98%, Recs, Disclaimer)
    
    FastAPI->>MySQL: INSERT INTO prediction_history (user_id, predicted_disease, confidence, ...)
    MySQL-->>FastAPI: Commit success (history_id=14)
    
    FastAPI-->>Streamlit: HTTP 200 OK (PredictionResponse JSON)
    Streamlit->>Patient: Renders Warning Badge, 99.98% Gauge, Next Steps & Disclaimer
```

---

## 7. Machine Learning Workflow Diagram

```mermaid
flowchart TD
    subgraph Data_Engineering ["1. Data Engineering & Hygiene"]
        RawData[("Raw Datasets<br>(4 CSV Files)")]
        Audit["Dataset Quality Audit & Profiling"]
        Dedup["Deduplication (3,854 duplicates removed in 100k data)"]
        ZeroCheck["Clinical Zero Detection (PIMA Glucose, Insulin, etc.)"]
        Split["Stratified Train/Test Split (80% Train, 20% Test)"]
    end

    subgraph Feature_Pipelines ["2. Leak-Free Preprocessing Pipelines"]
        TrainSet[("Training Set (80%)")]
        TestSet[("Untouched Test Set (20%)")]
        Imputer["SimpleImputer(strategy='median')"]
        OHE["OneHotEncoder(handle_unknown='ignore')"]
        Scaler["StandardScaler()"]
        ColTrans["ColumnTransformer"]
    end

    subgraph Model_Exploration ["3. Model Training & 5-Fold Cross-Validation"]
        CV5["5-Fold Stratified Cross-Validation"]
        Algs["Candidate Models:<br>- Logistic Regression<br>- Decision Trees<br>- Random Forests<br>- Gradient Boosting / HistGradientBoosting<br>- Gaussian Naive Bayes"]
        ScoreCV["F1-Score / R2 Model Selection"]
    end

    subgraph Serialization_Deployment ["4. Final Evaluation & Deployment"]
        TestEval["Final Evaluation on Untouched Test Set"]
        Metrics["Metrics Calculation:<br>- Accuracy, Precision, Recall, F1<br>- ROC-AUC & PR-AUC<br>- Brier Score Calibration<br>- Confusion Matrix"]
        Dump["joblib.dump(pipeline, 'model.joblib')"]
        APIInference["FastAPI Inference Engine"]
    end

    RawData --> Audit --> Dedup --> ZeroCheck --> Split
    Split --> TrainSet & TestSet
    TrainSet --> ColTrans
    ColTrans --> Imputer & OHE & Scaler
    ColTrans --> CV5
    CV5 --> Algs --> ScoreCV
    ScoreCV --> Dump
    TestSet --> TestEval
    Dump --> TestEval
    TestEval --> Metrics
    Dump --> APIInference
```

---

## 8. Backend API Workflow Diagram

```mermaid
flowchart LR
    ClientReq["Incoming HTTP Request"] --> CORS["CORSMiddleware"]
    CORS --> RouterDispatch{"Router Dispatcher"}

    RouterDispatch -->|/api/users| UsersRouter["users.py<br>(Register, Login, Profile)"]
    RouterDispatch -->|/api/health| HealthRouter["health.py<br>(Save & Get Records)"]
    RouterDispatch -->|/api/prediction| PredRouter["prediction.py<br>(Predict, History, Models)"]
    RouterDispatch -->|/api/medicines| MedRouter["medicines.py<br>(Search Catalog)"]
    RouterDispatch -->|/api/precautions| PrecRouter["precautions.py<br>(Category Search)"]
    RouterDispatch -->|/api/wellness| WellRouter["wellness.py<br>(Category Search)"]
    RouterDispatch -->|/api/hospitals| HospRouter["hospitals.py<br>(City Search)"]

    UsersRouter & HealthRouter & PredRouter & MedRouter & PrecRouter & WellRouter & HospRouter --> Pydantic["Pydantic Response Serialization"]
    Pydantic --> HTTPResponse["HTTP JSON Response (200, 201, 400, 401, 404, 422)"]
```
