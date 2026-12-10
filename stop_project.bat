@echo off
setlocal enabledelayedexpansion
title AI Healthcare Assistance System - Stop Services

echo ======================================================================
echo AI-BASED HEALTHCARE ASSISTANCE SYSTEM - STOPPING SERVICES
echo ======================================================================

REM 1. Terminate process on Port 8000 (FastAPI Backend)
set FOUND_8000=0
for /f "tokens=5" %%a in ('netstat -ano ^| findstr /R ":8000.*LISTENING"') do (
    set PID=%%a
    if "!PID!" neq "0" (
        echo Stopping FastAPI process with PID !PID! on port 8000...
        taskkill /PID !PID! /F >nul 2>&1
        set FOUND_8000=1
    )
)
if !FOUND_8000! equ 0 (
    echo [INFO] No active process found on port 8000.
) else (
    echo [OK] FastAPI Backend terminated.
)

REM 2. Terminate process on Port 8501 (Streamlit Frontend)
set FOUND_8501=0
for /f "tokens=5" %%a in ('netstat -ano ^| findstr /R ":8501.*LISTENING"') do (
    set PID=%%a
    if "!PID!" neq "0" (
        echo Stopping Streamlit process with PID !PID! on port 8501...
        taskkill /PID !PID! /F >nul 2>&1
        set FOUND_8501=1
    )
)
if !FOUND_8501! equ 0 (
    echo [INFO] No active process found on port 8501.
) else (
    echo [OK] Streamlit Frontend terminated.
)

echo.
echo ======================================================================
echo ALL PROJECT APPLICATION SERVICES HAVE BEEN STOPPED CLEANLY.
echo MySQL service remains untouched.
echo ======================================================================
pause
