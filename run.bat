@echo off
cd /d "%~dp0"
set "PYTHON_EXE=.venv\Scripts\python.exe"
if not exist "%PYTHON_EXE%" set "PYTHON_EXE=venv\Scripts\python.exe"
if not exist "%PYTHON_EXE%" (
    echo Virtual environment not found. Run: python -m venv .venv
    echo Then install: .venv\Scripts\python.exe -m pip install -r requirements.txt
    pause
    exit /b 1
)
"%PYTHON_EXE%" -m streamlit run app/main.py
pause
