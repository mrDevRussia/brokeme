@echo off
title brokeme - Local File Sharing Tool

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/
    echo.
    echo Or run install.bat first to set up dependencies
    pause
    exit /b 1
)

REM Run the application
python brokeme.py

pause
