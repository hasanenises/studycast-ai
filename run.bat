@echo off
cd /d "%~dp0"

if not exist "venv\Scripts\activate.bat" (
    echo Virtual environment not found. Create it with: python -m venv venv
    pause
    exit /b 1
)

call "venv\Scripts\activate.bat"
streamlit run app/main.py
pause
