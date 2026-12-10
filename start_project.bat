@echo off
setlocal
title AI Healthcare Assistance System - Master Launcher

cd /d "%~dp0"
echo ======================================================================
echo AI-BASED HEALTHCARE ASSISTANCE AND DISEASE PREDICTION SYSTEM
echo MASTER ONE-CLICK LOCALHOST LAUNCHER
echo ======================================================================

REM 1. Verify Virtual Environment
echo [1/4] Checking Python Virtual Environment...
if not exist "venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found at .\venv\Scripts\python.exe!
    echo Please create the virtual environment and install requirements first.
    pause
    exit /b 1
)
echo       Virtual environment verified: .\venv\Scripts\python.exe

REM 2. Verify MySQL Database Connectivity
echo [2/4] Verifying MySQL Database (healthcare_db on port 3307)...
.\venv\Scripts\python.exe -c "
import os, sys, mysql.connector
from dotenv import load_dotenv
load_dotenv()
try:
    conn = mysql.connector.connect(
        host=os.getenv('MYSQL_HOST', 'localhost'),
        port=int(os.getenv('MYSQL_PORT', 3307)),
        user=os.getenv('MYSQL_USER', 'root'),
        password=os.getenv('MYSQL_PASSWORD', ''),
        database=os.getenv('MYSQL_DATABASE', 'healthcare_db')
    )
    conn.close()
    sys.exit(0)
except Exception as e:
    sys.exit(1)
"
if %ERRORLEVEL% neq 0 (
    echo [WARNING] Could not connect to MySQL database on port 3307.
    echo Please ensure MySQL 8.0 server is running on port 3307 with healthcare_db initialized.
    echo The application will attempt to launch, but database queries may fail.
) else (
    echo       MySQL connection verified successfully on port 3307.
)

REM 3. Launch FastAPI Backend
echo [3/4] Launching FastAPI Backend on http://127.0.0.1:8000 ...
netstat -ano | findstr /R ":8000.*LISTENING" >nul
if %ERRORLEVEL% equ 0 (
    echo       FastAPI Backend is already running on port 8000.
) else (
    start "Healthcare - FastAPI Backend (Port 8000)" cmd /k "title FastAPI Backend && cd /d "%~dp0" && .\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000"
    timeout /t 2 >nul
)

REM 4. Launch Streamlit Frontend
echo [4/4] Launching Streamlit Frontend on http://127.0.0.1:8501 ...
netstat -ano | findstr /R ":8501.*LISTENING" >nul
if %ERRORLEVEL% equ 0 (
    echo       Streamlit Frontend is already running on port 8501.
) else (
    start "Healthcare - Streamlit Frontend (Port 8501)" cmd /k "title Streamlit Frontend && cd /d "%~dp0" && .\venv\Scripts\python.exe -m streamlit run frontend\app.py --server.address 127.0.0.1 --server.port 8501"
    timeout /t 3 >nul
)

REM 5. Open Web Browser
echo Opening application in default web browser...
start http://127.0.0.1:8501

echo.
echo ======================================================================
echo APPLICATION RUNNING SUCCESSFULLY!
echo ======================================================================
echo   - Streamlit Application : http://127.0.0.1:8501
echo   - FastAPI Backend API   : http://127.0.0.1:8000
echo   - Swagger API Docs      : http://127.0.0.1:8000/api/docs
echo   - MySQL Database Port   : 3307 (healthcare_db)
echo.
echo To terminate all application services cleanly, run: stop_project.bat
echo ======================================================================
echo.
pause
