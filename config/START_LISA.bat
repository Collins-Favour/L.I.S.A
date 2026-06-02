@echo off
REM LISA Quick Start for Windows

echo.
echo ============================================================
echo LISA - Voice Assistant System
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo Checking Python version...
python --version

REM Install dependencies if needed
echo.
echo Installing dependencies...
python -m pip install -q --upgrade pip
python -m pip install -q -r requirements.txt

if errorlevel 1 (
    echo WARNING: Some dependencies may not have installed correctly
    echo Check logs for details
)

REM Create logs directory
if not exist logs mkdir logs
echo Logs directory ready: .\logs\

REM Run tests
echo.
echo ============================================================
echo Running System Tests
echo ============================================================
python NEW_test_suite.py

REM Ask if user wants to continue
echo.
set /p continue="Start LISA? (Y/N): "
if /i "%continue%"=="Y" (
    echo.
    echo ============================================================
    echo LISA STARTING
    echo ============================================================
    echo.
    python NEW_main.py
) else (
    echo LISA startup cancelled
    echo Run manually: python NEW_main.py
)

pause
