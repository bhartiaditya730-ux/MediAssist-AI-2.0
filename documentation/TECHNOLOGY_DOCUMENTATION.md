# Technology Documentation: Full-Stack Healthcare Architecture

**Project Title:** AI-Based Healthcare Assistance and Disease Prediction System  
**Academic Level:** Second-Year B.Tech AI & Data Science / Machine Learning  
**Architecture Pattern:** Decoupled Multi-Tier Architecture (Client-Server-Database-Engine)  

---

## 1. System Ecosystem & Inter-Technology Communication

The application separates presentation, business logic, persistence, and machine learning inference into modular tiers communicating over established network protocols:

```mermaid
graph TD
    subgraph Presentation_Tier ["Presentation Tier (Streamlit)"]
        UI["Streamlit Frontend (Port 8501)"]
        Pages["Multi-Page Architecture<br>(Home, Register, Login, Prediction, Dashboard)"]
    end

    subgraph API_Tier ["Application & Routing Tier (FastAPI + Uvicorn)"]
        Uvicorn["Uvicorn ASGI Server (Port 8000)"]
        FastAPI["FastAPI Application"]
        Pydantic["Pydantic Data Schemas"]
        Routers["Modular Routers<br>(/users, /health, /prediction, /medicines, /precautions, /wellness, /hospitals)"]
    end

    subgraph Service_Tier ["Service & Inference Tier"]
        AuthService["Auth Service (Bcrypt Password Hashing)"]
        PredService["Prediction Service (Model Registry & Validation)"]
        Pipelines["Scikit-Learn Joblib Pipelines"]
    end

    subgraph Database_Tier ["Data Persistence Tier (MySQL)"]
        DBPool["MySQL Connection Pool (mysql-connector-python)"]
        MySQL["MySQL 8.0.45 Server (Port 3307)"]
        Tables["9 Relational Tables (healthcare_db)"]
    end

    %% Communication Links
    UI -->|HTTP / JSON REST API| Uvicorn
    Uvicorn --> FastAPI
    FastAPI --> Pydantic
    Pydantic --> Routers
    Routers --> AuthService
    Routers --> PredService
    PredService --> Pipelines
    Routers --> DBPool
    AuthService --> DBPool
    DBPool -->|TCP Connection Pool (Port 3307)| MySQL
    MySQL --> Tables
```

---

## 2. Technology Roles & Descriptions

### 2.1 Python (Runtime Environment)
- **Version:** Python 3.12.0 64-bit (`venv`).
- **Role:** Primary language across all tiers (data engineering, machine learning modeling, API backend services, and user interface scripts).
- **Justification:** Python offers the standard ecosystem for machine learning (`scikit-learn`, `numpy`, `pandas`) and modern asynchronous microservices (`FastAPI`, `Uvicorn`).

### 2.2 Streamlit (Frontend User Interface)
- **Role:** Interactive web presentation layer running on port `8501`.
- **Key Modules Used:** `st.sidebar.page_link()`, `st.tabs()`, `st.session_state`, `st.number_input()`, `st.multiselect()`, `st.expander()`.
- **How It Communicates:** Streamlit acts as an independent client. It does not execute raw SQL queries or load heavy ML model weights directly. Instead, it dispatches HTTP requests via the Python `requests` library to the FastAPI REST backend and renders JSON responses reactively.

### 2.3 FastAPI (Application Backend & REST API Framework)
- **Role:** High-performance RESTful API gateway running on port `8000`.
- **Key Capabilities:**
  - Automated OpenAPI documentation at `/api/docs` (Swagger UI).
  - Modular routing via `fastapi.APIRouter` with prefix namespacing (`/api/users`, `/api/health`, `/api/prediction`, etc.).
  - Request validation and serialization using **Pydantic** models.
  - Granular HTTP exception handling (`400 Bad Request`, `401 Unauthorized`, `404 Not Found`, `422 Unprocessable Entity`, `503 Service Unavailable`).

### 2.4 Uvicorn (ASGI Web Server)
- **Role:** Production ASGI (Asynchronous Server Gateway Interface) web server hosting the FastAPI application.
- **Protocol:** Serves HTTP/1.1 requests, handling concurrent requests efficiently via asynchronous event loops.

### 2.5 MySQL (Relational Database Management System)
- **Version:** MySQL Community Server 8.0.45 running on localhost port `3307`.
- **Database Name:** `healthcare_db`.
- **Role:** Persistent ACID-compliant storage for users, authentication hashes, health visits, prediction logs, and medical reference data.
- **Connection Mechanism:** Managed via `mysql-connector-python` using a managed connection pool (`pool_name="healthcare_pool"`, `pool_size=5`), preventing TCP socket exhaustion.

### 2.6 Pandas & NumPy (Data Processing & Linear Algebra)
- **Role in Project:**
  - `pandas.DataFrame`: Used during model training for dataset cleaning, deduplication, stratification, and feature column selection. Used at inference time to transform client input JSON dictionaries into aligned feature matrices.
  - `numpy`: Array manipulations, missing value masking (`np.nan`), vector indexing, and mathematical calculations.

### 2.7 Scikit-Learn (Machine Learning Framework)
- **Role:** Primary machine learning engine powering all 4 predictive pipelines:
  - `sklearn.pipeline.Pipeline`: Chains preprocessing steps directly to final estimators to guarantee leak-free execution.
  - `sklearn.compose.ColumnTransformer`: Simultaneously applies standard scaling to numeric columns and one-hot encoding to categorical variables.
  - Estimators used: `HistGradientBoostingClassifier`, `LogisticRegression`, `GaussianNB`, `RandomForestRegressor`, `DummyClassifier`, `DummyRegressor`.
  - Metrics: `accuracy_score`, `precision_score`, `recall_score`, `f1_score`, `roc_auc_score`, `precision_recall_curve`, `brier_score_loss`, `r2_score`, `mean_absolute_error`.

### 2.8 Joblib (Pipeline Serialization)
- **Role:** Serializes and deserializes fitted scikit-learn pipelines to `.joblib` files on disk.
- **Advantage:** Preserves internal transformer states, category levels, scaling means, variances, and tree structures with fast decompression speeds.

### 2.9 Matplotlib & Seaborn (Scientific Visualization)
- **Role:** Generated offline evaluation artifacts stored in `ml_models/`:
  - Confusion matrix heatmaps (`confusion_matrix.png`).
  - Receiver Operating Characteristic (ROC) and Precision-Recall (PR) curves (`roc_pr_curve.png`).
  - Model comparison performance bar charts (`comparison/*.png`).
  - Actuarial residual and actual vs. predicted regression charts (`residuals_plot.png`).

### 2.10 REST APIs & JSON Communication Protocol
- **Role:** Architectural contract decoupling the frontend from the backend.
- **Workflow:**
  1. Patient enters clinical parameters in Streamlit.
  2. Streamlit builds a validated JSON payload and sends an HTTP POST request to `http://127.0.0.1:8000/api/prediction/predict`.
  3. FastAPI parses the body through Pydantic `PredictionRequest`.
  4. Backend checks user session in MySQL, invokes the Joblib pipeline, calculates statistical probability scores, and records the event in `prediction_history`.
  5. Backend returns a `PredictionResponse` JSON object with risk tier, probability, and clinical recommendations.
  6. Streamlit updates reactive UI widgets without page reloading.
