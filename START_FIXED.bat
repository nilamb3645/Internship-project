@echo off
chcp 65001 >nul
cls
echo ========================================
echo Medical Store Management System
echo Error-Free Startup Script
echo ========================================
echo.

echo [1/5] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://python.org
    pause
    exit /b 1
)
echo OK: Python is installed

echo.
echo [2/5] Installing required packages...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    echo Trying individual packages...
    pip install flask flask-pymongo werkzeug python-dotenv reportlab pymongo
)

echo.
echo [3/5] Creating demo data...
python create_enhanced_demo_data.py
if %errorlevel% neq 0 (
    echo WARNING: Demo data creation failed, continuing...
)

echo.
echo [4/5] Testing application import...
python -c "import app_enhanced; print('App imports successfully')" 2>nul
if %errorlevel% neq 0 (
    echo ERROR: Application has import errors
    echo Trying basic app instead...
    python -c "import app; print('Basic app imports successfully')" 2>nul
    if %errorlevel% neq 0 (
        echo ERROR: Both applications have errors
        pause
        exit /b 1
    )
    set APP_FILE=app.py
) else (
    set APP_FILE=app_enhanced.py
)

echo.
echo [5/5] Starting application...
echo.
echo Application: %APP_FILE%
echo URL: http://localhost:5000
echo Username: admin
echo Password: admin123
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

timeout /t 2 /nobreak >nul
start http://localhost:5000

python %APP_FILE%