@echo off
REM Hospital Management System - Quick Start Script
REM This script sets up the environment and runs the application

echo.
echo =====================================================
echo   Hospital Management System
echo   Initializing Application...
echo =====================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.7+ from python.org
    pause
    exit /b 1
)

echo [✓] Python found
echo.

REM Check if required packages are installed
echo Checking dependencies...
python -c "import tkinter" >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: tkinter is not available
    echo On Windows, tkinter should be included with Python
    echo Please reinstall Python and check "tcl/tk and IDLE"
    pause
    exit /b 1
)
echo [✓] Tkinter available

python -c "import PIL" >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] Pillow not found - installing...
    pip install Pillow -q
)
echo [✓] Pillow available

python -c "import tkcalendar" >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] tkcalendar not found - installing...
    pip install tkcalendar -q
)
echo [✓] tkcalendar available

python -c "import reportlab" >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] reportlab not found - installing...
    pip install reportlab -q
)
echo [✓] reportlab available

echo.
echo =====================================================
echo   All dependencies verified. Starting application...
echo =====================================================
echo.

REM Create necessary directories if they don't exist
if not exist "data" mkdir data
if not exist "exports" mkdir exports
if not exist "patient_images" mkdir patient_images
if not exist "patient_documents" mkdir patient_documents

REM Start the application
python app.py

REM If application exits, show message
echo.
echo Application closed.
pause
