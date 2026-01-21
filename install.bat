@echo off
echo ============================================
echo  brokeme - Dependency Installation
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

echo [INFO] Python found!
echo.

REM Upgrade pip
echo [STEP 1/2] Upgrading pip...
python -m pip install --upgrade pip

echo.
echo [STEP 2/2] Installing dependencies...
python -m pip install -r requirements.txt

echo.
echo ============================================
echo  Installation Complete!
echo ============================================
echo.
echo You can now run START.bat to launch brokeme
echo.
pause
