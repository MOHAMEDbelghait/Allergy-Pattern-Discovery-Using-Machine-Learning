@echo off
rem Start the Allergy Pattern Discovery API (FastAPI + uvicorn).
rem Double-click this file or run:  backend\start.bat
cd /d "%~dp0"
if not exist .venv (
    echo Creating virtual environment...
    python -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
)
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
pause
