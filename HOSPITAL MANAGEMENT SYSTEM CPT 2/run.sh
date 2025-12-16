#!/bin/bash

# Hospital Management System - Quick Start Script
# This script sets up the environment and runs the application

echo ""
echo "====================================================="
echo "  Hospital Management System"
echo "  Initializing Application..."
echo "====================================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.7+ from python.org"
    exit 1
fi

echo "[✓] Python found"
echo ""

# Check if required packages are installed
echo "Checking dependencies..."

python3 -c "import tkinter" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Error: tkinter is not available"
    echo "On Ubuntu/Debian: sudo apt-get install python3-tk"
    echo "On Fedora: sudo dnf install python3-tkinter"
    echo "On macOS: brew install python-tk"
    exit 1
fi
echo "[✓] Tkinter available"

python3 -c "import PIL" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "[!] Pillow not found - installing..."
    pip3 install Pillow -q
fi
echo "[✓] Pillow available"

python3 -c "import tkcalendar" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "[!] tkcalendar not found - installing..."
    pip3 install tkcalendar -q
fi
echo "[✓] tkcalendar available"

python3 -c "import reportlab" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "[!] reportlab not found - installing..."
    pip3 install reportlab -q
fi
echo "[✓] reportlab available"

echo ""
echo "====================================================="
echo "  All dependencies verified. Starting application..."
echo "====================================================="
echo ""

# Create necessary directories if they don't exist
mkdir -p data
mkdir -p exports
mkdir -p patient_images
mkdir -p patient_documents

# Start the application
python3 app.py

# If application exits, show message
echo ""
echo "Application closed."
