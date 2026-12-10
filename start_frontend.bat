@echo off
setlocal
title Healthcare System - Streamlit Frontend

cd /d "%~dp0"
echo ======================================================================
echo AI-BASED HEALTHCARE ASSISTANCE - STREAMLIT FRONTEND
echo ======================================================================

REM 1. Check virtual environment
if not exist "venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found at .\venv\Scripts\python.exe!
    pause
    exit /b 1
)

REM 2. Check if port 8501 is already in use
netstat -ano | findstr /R ":8501.*LISTENING" >nul
if %ERRORLEVEL% equ 0 (
    echo [WARNING] Port 8501 is already in use.
    echo Please terminate the existing frontend or run stop_project.bat first.
    pause
    exit /b 1
)

echo Starting Streamlit application on http://127.0.0.1:8501 ...
echo Press Ctrl+C in this terminal to stop the frontend.
echo ======================================================================

.\venv\Scripts\python.exe -m streamlit run frontend\app.py --server.address 127.0.0.1 --server.port 8501
pause
