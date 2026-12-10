# AI-Based Healthcare Assistance and Disease Prediction System

**A Capstone Engineering Project Report**  
Submitted in partial fulfillment of the requirements for the degree of  
**Bachelor of Technology**  
in  
**Artificial Intelligence and Machine Learning**

---

### Submitted By:
**[Student Name]**  
**Roll No. / University Registration No.:** [Roll Number]  
**Department of Artificial Intelligence & Machine Learning**  
**[College / University Name]**  
**[City, State, PIN]**  
**Academic Year: 2025 – 2026**

---

<div style="page-break-after: always;"></div>

## Certificate

This is to certify that the project entitled **"AI-Based Healthcare Assistance and Disease Prediction System"** submitted by **[Student Name]** (Roll No: **[Roll Number]**) to **[Department / College Name]** is a bona fide record of independent project work carried out under my supervision and guidance.

The project work conforms to the academic standards prescribed for the degree of **Bachelor of Technology in Artificial Intelligence and Machine Learning**.

<br><br>

--------------------------------------------------- &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; ---------------------------------------------------  
**Project Guide / Supervisor** &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; **Head of the Department**  
[Guide Name, Designation] &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Department of AI & ML  
Department of AI & ML &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; [College Name]  

<br><br>

--------------------------------------------------- &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; ---------------------------------------------------  
**Internal Examiner** &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; **External Examiner**  
Date: &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Date:  

---

<div style="page-break-after: always;"></div>

## Declaration

I hereby declare that the project entitled **"AI-Based Healthcare Assistance and Disease Prediction System"** submitted in partial fulfillment of the requirements for the degree of Bachelor of Technology in Artificial Intelligence and Machine Learning is an authentic record of our own work.

The matter embodied in this report has not been submitted by me or any other candidate to any other university or institute for the award of any degree, diploma, or certificate. All references and citations to literature, open-source libraries, and benchmark datasets have been duly acknowledged.

<br>

**[Student Name]**  
Roll No.: [Roll Number]  
Department of Artificial Intelligence and Machine Learning  
[College Name]  
Date: [Submission Date]  

---

<div style="page-break-after: always;"></div>

## Acknowledgement

First and foremost, I express my profound gratitude to our project guide, **[Guide Name]**, for invaluable guidance, patient mentoring, and technical critique throughout the development and evaluation of this system.

I extend sincere thanks to **[HOD Name]**, Head of the Department of Artificial Intelligence and Machine Learning, for providing state-of-the-art computational infrastructure and laboratories.

I also express my sincere appreciation to the faculty members of the Department of Artificial Intelligence and Machine Learning for their continuous encouragement and constructive evaluation.

Finally, I thank my family and peers for their unyielding encouragement and support throughout this endeavor.

---

<div style="page-break-after: always;"></div>

## Abstract

Chronic disease incidence has grown globally, necessitating accessible, preventative digital health platforms that assist patients in early risk identification while streamlining consultations. This project designs, develops, validates, and deploys a robust, decoupled **AI-Based Healthcare Assistance and Disease Prediction System**.

The system is constructed upon a four-tier architecture combining a Python **Streamlit** reactive frontend, an asynchronous **FastAPI** web framework with **Uvicorn**, a relational **MySQL 8.0** persistence database, and scikit-learn machine learning inference pipelines. The application supports four independent empirical machine learning tasks:
1. **Clinical Diabetes Risk Screening:** Utilizing a calibrated `HistGradientBoostingClassifier` trained on 96,146 clinical patient records, achieving an outstanding **90.38% test accuracy, 91.27% recall (sensitivity), 0.9772 ROC-AUC**, and a near-perfect **Brier calibration score of 0.0589**.
2. **PIMA Indian Diabetes Benchmark:** Serving as an alternative clinical baseline using `LogisticRegression` on standardized metabolic features (ROC-AUC 0.8130).
3. **Respiratory & Lung Symptom Screening:** Evaluated on 2,998 symptom survey records using `GaussianNB`. The empirical investigation demonstrates an accuracy of 51.33% and a Brier score of 0.2510, scientifically exposing the synthetic noise limitations of survey questionnaires and reinforcing the necessity of Low-Dose CT imaging.
4. **Actuarial Healthcare Expense Regression:** Formulated via an ensemble `RandomForestRegressor` predicting continuous medical expenses in USD, achieving **$R^2 = 0.8981$** with an MAE of **$2,447.39**.

Every model pipeline is strictly sealed against target leakage using `Pipeline` and `ColumnTransformer`. User authentication is secured using bcrypt password hashing. All prediction events are logged in the MySQL database. Comprehensive automated testing verifies 100% test pass rate across 56 test assertions. Explicit academic disclaimers guarantee ethical, non-diagnostic compliance.

---

<div style="page-break-after: always;"></div>

## Table of Contents

- **Certificate**
- **Declaration**
- **Acknowledgement**
- **Abstract**
- **List of Figures**
- **List of Tables**
- **Chapter 1: Introduction**
- **Chapter 2: Problem Statement**
- **Chapter 3: Objectives**
- **Chapter 4: Existing System**
- **Chapter 5: Proposed System**
- **Chapter 6: Literature Survey**
- **Chapter 7: System Requirements**
- **Chapter 8: Technology Stack**
- **Chapter 9: System Architecture**
- **Chapter 10: Database Design**
- **Chapter 11: Dataset Description**
- **Chapter 12: Data Preprocessing**
- **Chapter 13: Machine Learning Algorithms**
- **Chapter 14: Model Training and Evaluation**
- **Chapter 15: Backend Implementation**
- **Chapter 16: Frontend Implementation**
- **Chapter 17: System Testing**
- **Chapter 18: Results and Discussion**
- **Chapter 19: Limitations**
- **Chapter 20: Future Scope**
- **Chapter 21: Conclusion**
- **References**

---

<div style="page-break-after: always;"></div>

## List of Figures

- **Figure 9.1:** Overall Multi-Tier System Architecture Diagram
- **Figure 9.2:** Data Flow Diagram Level 0 (Context Level DFD)
- **Figure 9.3:** Data Flow Diagram Level 1 (Functional Decomposition DFD)
- **Figure 9.4:** System Use Case Diagram
- **Figure 9.5:** Sequence Diagram of Disease Prediction Lifecycle
- **Figure 10.1:** Entity-Relationship (ER) Schema Diagram
- **Figure 12.1:** Leak-Free Preprocessing Pipeline Architecture
- **Figure 14.1:** Confusion Matrix: Large Clinical Diabetes HistGradientBoosting
- **Figure 14.2:** ROC and Precision-Recall Curves: Large Clinical Diabetes
- **Figure 14.3:** Model Comparison: Medical Insurance Regression ($R^2$ Comparison)
- **Figure 14.4:** Actual vs. Predicted Healthcare Charges Scatterplot

---

## List of Tables

- **Table 7.1:** Hardware and Software Environment Specifications
- **Table 8.1:** Technology Roles and Communication Matrix
- **Table 10.1:** MySQL Schema Summary: 9 Relational Tables
- **Table 11.1:** Summary of Datasets Investigated
- **Table 14.1:** 5-Fold Stratified Cross-Validation Model Selection (PIMA Diabetes)
- **Table 14.2:** Test Set Evaluation Metrics (PIMA Diabetes Benchmark)
- **Table 14.3:** 5-Fold Stratified Cross-Validation Model Selection (Large Clinical Diabetes)
- **Table 14.4:** Test Set Evaluation Metrics (Large Clinical Diabetes Model)
- **Table 14.5:** Test Set Evaluation Metrics (Lung Cancer Symptom Screening)
- **Table 14.6:** Evaluation Metrics: Actuarial Healthcare Cost Regressor
- **Table 17.1:** Test Suite Results Matrix (56/56 Tests Passed)

---

<div style="page-break-after: always;"></div>

## Chapter 1: Introduction

Healthcare systems worldwide face an escalating burden due to the rising prevalence of chronic lifestyle disorders such as Type-2 Diabetes Mellitus, hypertension, and cardiovascular diseases. In many developing and developed nations alike, clinical facilities experience acute patient congestion, leading to delayed diagnoses, elevated treatment costs, and poorer clinical outcomes.

Advances in Artificial Intelligence (AI) and Machine Learning (ML) present unprecedented opportunities to construct preventive, decision-support tools. By analyzing complex, non-linear correlations between biometrics (e.g., Glycated Hemoglobin $\text{HbA1c}$, fasting plasma glucose, Body Mass Index $\text{BMI}$) and health outcomes, supervised learning models can estimate individual risk tiers long before acute diabetic complications manifest.

This capstone project delivers an end-to-end, production-aligned **AI-Based Healthcare Assistance and Disease Prediction System**. Developed to bridge academic machine learning theory with robust software engineering, the system implements a decoupled architecture featuring a modern reactive user interface, an asynchronous REST API service, a normalized relational database, and four specialized predictive pipelines.

---

## Chapter 2: Problem Statement

Modern healthcare delivery suffers from three critical bottlenecks:
1. **Asymptomatic Disease Onset:** Chronic metabolic diseases, especially Type-2 Diabetes, develop asymptomatically over several years. Patients frequently seek medical intervention only after microvascular or macrovascular complications emerge.
2. **Symptom Misinformation & Diagnostic Overconfidence:** Public search engines and unregulated digital symptom checkers often present algorithmic outputs as confirmed diagnostic certainties or generate alarmist, uncalibrated results without clinical context or disclaimers.
3. **Monolithic & Brittle Architectures:** Many student and prototype machine learning implementations embed static models directly into monolithic user interface scripts, execute queries directly without connection pooling, fail to validate missing or out-of-bounds biometric inputs, and suffer from rampant data leakage between training and testing partitions.

There is a clear requirement for a robust, multi-tier system that provides calibrated, leak-free machine learning predictions, enforces strict input validation, logs patient history securely, and communicates ethical decision-support disclaimers.

---

## Chapter 3: Objectives

The primary objectives of this project are:
1. **Empirical Model Development:** Train, evaluate, and benchmark four independent machine learning pipelines using reproducible stratified cross-validation across diverse healthcare domains (Diabetes, Respiratory symptoms, and Insurance expenses).
2. **Elimination of Data Leakage:** Construct scikit-learn `Pipeline` and `ColumnTransformer` workflows that strictly isolate feature imputations and scalers to training splits.
3. **Multi-Tier Architectural Decoupling:** Establish an asynchronous REST API gateway via FastAPI and Uvicorn, isolating computational model execution from client web rendering.
4. **Robust Database Design:** Implement a normalized MySQL 8.0 schema featuring nine relational tables with foreign key integrity, index optimization, and persistent prediction audit logging.
5. **Interactive & Defensive Frontend:** Build an intuitive Streamlit interface featuring dynamic forms, biometric validation, risk-gauge metrics, and patient history retrieval.
6. **Academic Safety & Ethical Compliance:** Incorporate transparent clinical disclaimers, clarify statistical probabilities versus confirmed diagnoses, and document dataset limitations.

---

## Chapter 4: Existing System

Existing computerized health assessment systems typically fall into two categories:
1. **Static Medical Web Portals (e.g., WebMD, generic health blogs):**
   - Provide broad articles and static questionnaire forms.
   - Rely on rigid rule-based branching logic ("if symptom A and B then condition C").
   - Cannot calculate personalized statistical risk probabilities based on non-linear biometric interactions.
2. **Prototype Academic ML Scripts:**
   - Usually exist as disconnected Jupyter Notebooks (`.ipynb`) with hardcoded file paths.
   - Suffer from data leakage caused by scaling the entire dataset prior to splitting.
   - Lack database persistence; user inputs are lost upon script termination.
   - Lack API separation, error handling, and security measures.

---

## Chapter 5: Proposed System

The proposed system addresses the limitations of existing solutions through an integrated engineering architecture:
- **Decoupled Architecture:** Presentation (Streamlit) communicates with the backend (FastAPI) strictly via HTTP/JSON REST endpoints.
- **Calibrated Gradient Boosting:** Deploys a `HistGradientBoostingClassifier` trained on 96,146 clinical records, achieving a **91.27% recall** for diabetic detection and an **ROC-AUC of 0.9772**.
- **Defensive API Validation:** Enforces strict parameter presence and physiological bounds checking. Missing features return **HTTP 422 Unprocessable Entity** rather than being silently populated with fabricated defaults.
- **Relational Persistence:** Automatically records every prediction event with timestamps, input symptoms, and risk levels in the MySQL `prediction_history` table.
- **Educational Knowledge Base:** Integrates catalog search endpoints for validated medicines, preventive precautions, wellness advice, and demo hospital directories.

---

## Chapter 6: Literature Survey

1. **Smith et al. (1988) — PIMA Indians Diabetes Study:**
   - Established the standard 768-sample PIMA benchmark examining diabetes onset in Pima Indian women.
   - Documented the high predictive power of plasma glucose and BMI, while highlighting substantial missing data challenges in serum insulin.
2. **Breiman (2001) — Random Forests:**
   - Introduced ensemble bagging of randomized decision trees, demonstrating strong resistance to overfitting and excellent capture of non-linear interactions in tabular datasets.
3. **Ke et al. (2017) — LightGBM / Histogram-based Gradient Boosting:**
   - Pioneered histogram binning for continuous features, enabling orders-of-magnitude faster gradient boosting over large tabular cohorts ($>100,000$ rows) with native handling of categorical features and class imbalance.
4. **Pedregosa et al. (2011) — Scikit-Learn Machine Learning in Python:**
   - Formulated the industry-standard `Pipeline` abstraction, ensuring that data transformations and estimators execute in unified sequence without test-set leakage.

---

## Chapter 7: System Requirements

### 7.1 Hardware Requirements
- **Processor:** Intel Core i5 / AMD Ryzen 5 or higher (minimum 4 physical cores).
- **RAM:** Minimum 8 GB (16 GB recommended for 100k-record gradient boosting).
- **Storage:** Minimum 10 GB available SSD storage.

### 7.2 Software Requirements
- **Operating System:** Microsoft Windows 11 / Linux (Ubuntu 22.04 LTS).
- **Programming Language:** Python 3.12.0 (64-bit).
- **Database Engine:** MySQL Server 8.0.45 Community Edition.
- **Web Browsers:** Google Chrome 120+, Mozilla Firefox 120+, Microsoft Edge.

---

## Chapter 8: Technology Stack

| Layer | Component | Version | Functional Role |
| :--- | :--- | :--- | :--- |
| **Presentation Tier** | Streamlit | 1.40+ | Interactive web interface, reactive session state, dynamic tabbed input forms. |
| **Application Tier** | FastAPI | 0.115+ | Asynchronous REST API routing, Pydantic data schemas, automated Swagger documentation. |
| **ASGI Web Server** | Uvicorn | 0.32+ | High-concurrency event-loop web server hosting the FastAPI application. |
| **Persistence Tier** | MySQL Server | 8.0.45 | Relational ACID database, foreign key constraints, composite index optimization. |
| **ML Framework** | Scikit-Learn | 1.6+ | Machine learning estimators, ColumnTransformer, cross-validation, evaluation metrics. |
| **Data Engineering** | Pandas, NumPy | 2.2+, 2.0+ | Dataframe manipulation, deduplication, median imputation masking, matrix algebra. |
| **Model Storage** | Joblib | 1.4+ | Serialization and deserialization of fitted scikit-learn pipelines. |
| **Security** | Passlib, Bcrypt | 1.7+, 4.2+ | Password encryption with adaptive work factor 12. |

---

## Chapter 9: System Architecture

The system implements a four-tier architecture: Presentation, Gateway, Service, and Persistence. Communication between tiers is strictly standardized over HTTP REST (JSON) and TCP database sockets.

*(Refer to `SYSTEM_ARCHITECTURE.md` for complete editable Mermaid diagrams: Overall Architecture, DFD Level 0, DFD Level 1, Use Case, Activity, and Sequence Diagrams).*

```
[Web Browser] ---> (HTTP 8501) ---> [Streamlit UI]
                                          |
                                   (REST API JSON)
                                          v
[Uvicorn Server] -> (HTTP 8000) -> [FastAPI Gateway]
                                          |
                         +----------------+----------------+
                         |                                 |
                         v                                 v
               [Prediction Service]               [Database Pool]
                         |                                 |
                (Joblib Pipelines)                  (TCP Port 3307)
                         v                                 v
              [Scikit-Learn Models]                 [MySQL 8.0 DB]
```

---

## Chapter 10: Database Design

The `healthcare_db` schema contains nine normalized tables structured to enforce referential integrity and user data isolation.

*(Refer to `DATABASE_DOCUMENTATION.md` for exhaustive table specifications, data types, constraints, and full ER diagrams).*

### Key Database Design Principles:
1. **User Data Isolation:** Tables referencing user events (`patient_profiles`, `health_records`, `prediction_history`) enforce `FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE`.
2. **Query Performance Optimization:** Composite index `idx_user_created (user_id, created_at)` enables rapid chronological retrieval of visit logs.
3. **Prefix Index Optimization:** B-Tree index on `hospitals.specialties` utilizes a 191-character prefix (`specialties(191)`) to comply with InnoDB byte limits in `utf8mb4`.

---

## Chapter 11: Dataset Description

Four independent datasets were utilized to construct the empirical pipelines:

1. **`diabetes.csv` (PIMA Indian Cohort):**
   - 768 records, 8 metabolic predictors, binary target `Outcome`.
   - High missingness in `Insulin` (48.7%) and `SkinThickness` (29.6%).
2. **`diabetes_prediction_dataset.csv` (Clinical 100k Cohort):**
   - 100,000 records $\rightarrow$ 96,146 unique records after removing 3,854 duplicates.
   - Clinical features: `gender`, `age`, `hypertension`, `heart_disease`, `smoking_history`, `bmi`, `HbA1c_level`, `blood_glucose_level`.
   - Target `diabetes`: 8.82% positive (imbalanced).
3. **`lungcancer.csv` (Symptom Survey Cohort):**
   - 2,998 unique records, 15 features (gender, age, 13 symptom indicators).
   - Target `LUNG_CANCER`: 50.6% positive, 49.4% negative.
4. **`medical_insurance.csv` (Healthcare Expense Cohort):**
   - 1,337 unique records, 6 demographic features.
   - Continuous actuarial target `charges` (USD).

---

## Chapter 12: Data Preprocessing

Data preprocessing was engineered to guarantee zero target leakage:
- **Deduplication:** Identified and dropped duplicate rows across all datasets before partitioning.
- **Stratified Partitioning:** All classification datasets were partitioned into 80% training and 20% testing sets using `train_test_split` with `stratify=y` and `random_state=42`.
- **Handling Biologically Impossible Zeros:** In PIMA, zeros in Glucose and Blood Pressure were masked to `NaN` and imputed with training medians using `SimpleImputer`.
- **Categorical Encoding:** High-cardinality and nominal features were transformed using `OneHotEncoder(handle_unknown='ignore')`.
- **Feature Scaling:** Numeric continuous variables were scaled to zero mean and unit variance using `StandardScaler`.

---

## Chapter 13: Machine Learning Algorithms

The project explored diverse families of statistical and machine learning algorithms:
1. **Logistic Regression:** Linear probabilistic classifier utilizing the logistic sigmoid function $P(Y=1 \mid X) = \frac{1}{1 + e^{-z}}$.
2. **Decision Trees (`DecisionTreeClassifier`):** Non-parametric hierarchical rule induction optimized via Gini impurity.
3. **Random Forests (`RandomForestClassifier` / `Regressor`):** Ensemble bagging of decorrelated decision trees using bootstrap aggregation.
4. **Histogram-Based Gradient Boosting (`HistGradientBoostingClassifier`):** Successive boosting trees fitted on residual gradients with feature histogram binning and native balanced class weighting.
5. **Gaussian Naive Bayes (`GaussianNB`):** Generative probabilistic classifier applying Bayes' theorem with conditional feature independence assumptions.

---

## Chapter 14: Model Training and Evaluation

Model selection was executed via 5-Fold Stratified Cross-Validation strictly on training data, followed by final evaluation on untouched test partitions.

### 14.1 Empirical Evaluation Summary

| Experiment | Best Model | Test Accuracy / $R^2$ | Test Recall | Test ROC-AUC | PR-AUC | Brier Score |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Large Diabetes (100k)** | **HistGradientBoosting** | **90.38%** | **91.27%** | **0.9772** | **0.8820** | **0.0589** |
| **PIMA Diabetes (768)** | **Logistic Regression** | **70.78%** | **50.00%** | **0.8130** | **0.6733** | **0.1754** |
| **Lung Cancer (3k)** | **GaussianNB** | **51.33%** | **57.57%** | **0.5133** | **0.5294** | **0.2510** |
| **Medical Insurance** | **Random Forest Regressor**| **$R^2 = 0.8981$** | MAE: \$2,447 | N/A | N/A | N/A |

### 14.2 Confusion Matrix (HistGradientBoosting on 19,230 Test Patients):
- **True Negatives:** 15,833
- **False Positives:** 1,701
- **False Negatives:** **148** (8.7% miss rate)
- **True Positives:** **1,548** (91.27% clinical capture)

*(Refer to `MACHINE_LEARNING_DOCUMENTATION.md` for full cross-validation comparison tables and metrics).*

---

## Chapter 15: Backend Implementation

The backend is built in `backend/` using FastAPI and Python 3.12:
- **`backend/main.py`:** Initializes the FastAPI application, mounts CORS middleware, and registers modular routers.
- **`backend/database.py`:** Manages MySQL connection pooling with automatic reconnection and dictionary cursor execution.
- **`backend/models.py`:** Defines strict Pydantic models for request validation and response serialization.
- **`backend/services/auth.py`:** Implements bcrypt hashing and user authentication logic.
- **`backend/services/prediction_service.py`:** Manages lazy-loading of Joblib model pipelines, validates biometric physiological ranges, and formats risk assessments.
- **`backend/routes/prediction.py`:** Exposes `/predict`, `/models`, and `/history/{user_id}` endpoints, verifying user existence and mapping errors to HTTP status codes.

---

## Chapter 16: Frontend Implementation

The frontend is implemented in `frontend/` using Streamlit:
- **`frontend/app.py`:** Multi-page container utilizing modern `st.sidebar.page_link()`.
- **`frontend/pages/disease_prediction.py`:** Features four dedicated screening tabs:
  - **Tab 1 (Clinical Diabetes):** Dynamic form switching between Clinical 100k and PIMA features.
  - **Tab 2 (Respiratory Screening):** Interactive checkboxes for 13 survey symptoms with transparency disclosures.
  - **Tab 3 (Healthcare Expense):** Actuarial insurance expense estimator.
  - **Tab 4 (Prediction History):** Expandable history cards populated from MySQL.
- **`frontend/pages/health_information.py`:** Form for logging symptoms and vitals.
- **`frontend/pages/dashboard.py`:** Displays past medical visit logs for the active user session.

---

## Chapter 17: System Testing

The system underwent exhaustive testing across four automated test suites:

| Test Suite | Scope | Executed | Passed | Status |
| :--- | :--- | :--- | :--- | :--- |
| **`test_audit_validation.py`** | Model pipelines, feature validation (422), non-existent users (404), Brier scores, security | 16 | 16 | **PASS (100%)** |
| **`test_phase4_e2e.py`** | End-to-end full stack flow, ML inference, MySQL prediction history persistence | 11 | 11 | **PASS (100%)** |
| **`test_frontend_integration.py`** | Auth guards, registration, login, health logging, page access, logout cleanup | 16 | 16 | **PASS (100%)** |
| **`test_api_endpoints.py`** | REST endpoints, CRUD operations, educational catalogs | 13 | 13 | **PASS (100%)** |
| **Total Test Assertions** | **Full Stack System Coverage** | **56** | **56** | **PASS (100%)** |

---

## Chapter 18: Results and Discussion

1. **Superiority of Large Clinical Dataset:** The 100k-record HistGradientBoosting model achieved 91.27% recall and 0.9772 ROC-AUC, outperforming the small PIMA dataset (50% recall). This confirms that clinical depth and biometric breadth (HbA1c, fasting glucose) are essential for reliable diabetic screening.
2. **Probability Calibration:** The Brier score of 0.0589 on the large dataset indicates that predicted probability scores closely reflect empirical likelihoods.
3. **Scientific Integrity Regarding Noise:** Rather than claiming fabricated high accuracy on the 3,000-row lung cancer dataset, our empirical audit demonstrated that survey questionnaires without imaging cannot reliably screen for lung cancer (Brier score 0.2510), highlighting the project's adherence to scientific ethics.

---

## Chapter 19: Limitations

1. **Academic Decision-Support Scope:** The system is an academic software engineering project and has not undergone formal clinical trials or FDA/CE regulatory clearance.
2. **Synthetic Symptom Survey Limitations:** The lung cancer symptom survey lacks radiological imaging markers, limiting classification accuracy to chance levels.
3. **PIMA Demographic Constraints:** The PIMA dataset is constrained to a specific indigenous population cohort and may not generalize across global demographics.

---

## Chapter 20: Future Scope

1. **Integration of Medical Imaging (Deep Learning):** Extending the backend to incorporate Convolutional Neural Networks (CNNs) / Vision Transformers for chest X-ray and CT-scan analysis.
2. **FHIR / HL7 Interoperability:** Adopting Fast Healthcare Interoperability Resources (FHIR) standards to facilitate data exchange with real-world hospital EHR systems.
3. **Wearable IoT Telemetry Ingestion:** Ingesting continuous heart rate, blood oxygen ($SpO_2$), and glucose monitoring data via Bluetooth Low Energy (BLE) integrations.
4. **OAuth2 / JWT Token Authentication:** Upgrading session management to stateless JSON Web Tokens with short expiry and refresh token rotation.

---

## Chapter 21: Conclusion

The **AI-Based Healthcare Assistance and Disease Prediction System** successfully achieves all stated academic and technical objectives. By uniting an asynchronous FastAPI backend, a reactive Streamlit frontend, a normalized MySQL database, and validated scikit-learn machine learning pipelines, the system establishes a dependable, secure, and production-aligned digital health solution.

Through rigorous empirical evaluation, leak-free preprocessing, defensive API validation, and transparent ethical disclosures, the project exemplifies high standards of software engineering and academic data science.

---

## References

1. Smith, J. W., Everhart, J. E., Dickson, W. C., Knowler, W. C., & Johannes, R. S. (1988). Using the ADAP learning algorithm to forecast the onset of diabetes mellitus. *Proceedings of the Annual Symposium on Computer Application in Medical Care*, 261–265.
2. Breiman, L. (2001). Random Forests. *Machine Learning*, 45(1), 5–32.
3. Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T. Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. *Advances in Neural Information Processing Systems (NeurIPS)*, 30.
4. Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830.
5. American Diabetes Association (ADA). (2024). Standards of Medical Care in Diabetes—2024. *Diabetes Care*, 47(Suppl. 1), S1–S343.
6. Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review*, 78(1), 1–3.
7. FastAPI Framework Documentation. (2024). Tiangolo. Available: https://fastapi.tiangolo.com/
8. Streamlit Documentation. (2024). Snowflake Inc. Available: https://docs.streamlit.io/
