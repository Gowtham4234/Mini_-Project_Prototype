@echo off
REM PhishGuard - Startup Script for Windows
REM This script sets up and runs the PhishGuard application

cls
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║        PhishGuard - Email Phishing Detection System        ║
echo ║                 Startup Script                              ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo [1/4] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        echo Please ensure Python 3.8+ is installed
        pause
        exit /b 1
    )
    echo ✓ Virtual environment created
) else (
    echo [1/4] Virtual environment already exists
)

REM Activate virtual environment
echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo ✓ Virtual environment activated

REM Install dependencies
echo [3/4] Installing dependencies...
pip install -r requirements.txt > nul 2>&1
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    echo Trying alternative install method...
    pip install --upgrade -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Installation failed. Check your internet connection.
        pause
        exit /b 1
    )
)
echo ✓ Dependencies installed

REM Initialize application
echo [4/4] Initializing application...
python initialize.py
if errorlevel 1 (
    echo WARNING: Initialization had some issues, but continuing...
)
echo ✓ Application initialized

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║              🚀 STARTING APPLICATION 🚀                    ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Access the application at: http://localhost:5000
echo.
echo Test Credentials:
echo   Email: test@example.com
echo   Password: password123
echo.
echo Press Ctrl+C to stop the server
echo.

REM Run Flask application
python run.py

pause
