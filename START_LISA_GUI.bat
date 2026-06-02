@echo off
REM ============================================================
REM LISA Voice Assistant - GUI Launcher
REM ============================================================

cd /d "%~dp0"

REM Check if we're in LISA folder
if not exist "core\NEW_gui.py" (
    echo Error: Could not find core\NEW_gui.py
    echo Make sure you're running this from the LISA directory
    pause
    exit /b 1
)

echo.
echo ============================================================
echo LISA Voice Assistant - GUI Mode
echo ============================================================
echo.

REM Run GUI program
echo Starting LISA GUI...
echo.
python core\NEW_gui.py

pause
