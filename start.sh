#!/bin/bash

echo "============================================"
echo "  brokeme - Local File Sharing Tool"
echo "============================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null
then
    echo "[ERROR] Python 3 is not installed"
    echo "Please install Python 3 from your package manager"
    exit 1
fi

echo "[INFO] Launching brokeme..."
echo ""

# Run the application
python3 brokeme.py
