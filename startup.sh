#!/bin/bash

# PhishGuard - Startup Script for Linux/Mac
# This script sets up and runs the PhishGuard application

clear

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║        PhishGuard - Email Phishing Detection System        ║"
echo "║                 Startup Script                              ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "✓ Python $(python3 --version) detected"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "[1/4] Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to create virtual environment"
        exit 1
    fi
    echo "✓ Virtual environment created"
else
    echo "[1/4] Virtual environment already exists"
fi

# Activate virtual environment
echo "[2/4] Activating virtual environment..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to activate virtual environment"
    exit 1
fi
echo "✓ Virtual environment activated"

# Install dependencies
echo "[3/4] Installing dependencies..."
pip install -q -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    echo "Trying with --upgrade flag..."
    pip install --upgrade -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "ERROR: Installation failed. Check your internet connection."
        exit 1
    fi
fi
echo "✓ Dependencies installed"

# Initialize application
echo "[4/4] Initializing application..."
python initialize.py
if [ $? -ne 0 ]; then
    echo "WARNING: Initialization had some issues, but continuing..."
fi
echo "✓ Application initialized"

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║              🚀 STARTING APPLICATION 🚀                    ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "Access the application at: http://localhost:5000"
echo ""
echo "Test Credentials:"
echo "  Email: test@example.com"
echo "  Password: password123"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run Flask application
python run.py

# Keep terminal open if script was executed directly
read -p "Press Enter to exit..."
