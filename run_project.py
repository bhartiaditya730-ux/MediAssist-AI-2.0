"""
Single-Command Project Launcher

Starts both the FastAPI backend server (Port 8000) and the
Streamlit frontend user interface (Port 8501) as concurrent processes.
Handles graceful termination on Ctrl+C.
"""

import sys
import subprocess
import time
import os
import signal

def main():
    print("=" * 70)
    print("AI-BASED HEALTHCARE ASSISTANCE AND DISEASE PREDICTION SYSTEM")
    print("Starting Multi-Tier Services (FastAPI + Streamlit)...")
    print("=" * 70)

    python_exe = sys.executable

    # 1. Start FastAPI Backend
    print("\n[1/2] Launching FastAPI Backend on http://127.0.0.1:8000 ...")
    backend_cmd = [
        python_exe, "-m", "uvicorn", "backend.main:app",
        "--host", "127.0.0.1",
        "--port", "8000"
    ]
    backend_proc = subprocess.Popen(backend_cmd)

    # Allow backend 2 seconds to initialize
    time.sleep(2)

    # 2. Start Streamlit Frontend
    print("[2/2] Launching Streamlit Frontend on http://localhost:8501 ...")
    frontend_cmd = [
        python_exe, "-m", "streamlit", "run", "frontend/app.py",
        "--server.port", "8501"
    ]
    frontend_proc = subprocess.Popen(frontend_cmd)

    print("\n" + "=" * 70)
    print("ALL SERVICES ACTIVE AND OPERATIONAL:")
    print("  - Streamlit Application: http://localhost:8501")
    print("  - FastAPI Swagger UI:    http://127.0.0.1:8000/api/docs")
    print("  - MySQL Server Port:     3307 / 3306 (healthcare_db)")
    print("\nPress Ctrl+C to gracefully shut down both services.")
    print("=" * 70 + "\n")

    try:
        while True:
            time.sleep(1)
            # Check if either process terminated unexpectedly
            if backend_proc.poll() is not None:
                print("Backend process exited unexpectedly.")
                break
            if frontend_proc.poll() is not None:
                print("Frontend process exited.")
                break
    except KeyboardInterrupt:
        print("\nShutting down services gracefully...")
    finally:
        if backend_proc.poll() is None:
            backend_proc.terminate()
        if frontend_proc.poll() is None:
            frontend_proc.terminate()
        print("All processes stopped. Goodbye!")

if __name__ == "__main__":
    main()
