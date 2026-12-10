@echo off
setlocal
title Healthcare System - FastAPI Backend

cd /d "%~dp0"
echo ======================================================================
echo AI-BASED HEALTHCARE ASSISTANCE - FASTAPI BACKEND
echo ======================================================================

REM 1. Check virtual environment
if not exist "venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found at .\venv\Scripts\python.exe!
    echo Please create the virtual environment and install requirements first.
    pause
    exit /b 1
)

REM 2. Check if port 8000 is already in use
netstat -ano | findstr /R ":8000.*LISTENING" >nul
if %ERRORLEVEL% equ 0 (
    echo [WARNING] Port 8000 is already in use by another process.
    echo Please terminate the existing server or run stop_project.bat first.
    pause
    exit /b 1
)

echo Starting FastAPI server with Uvicorn on http://127.0.0.1:8000 ...
echo Interactive Swagger Documentation available at: http://127.0.0.1:8000/api/docs
echo Press Ctrl+C to stop the backend.
echo ======================================================================

.\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
pause
