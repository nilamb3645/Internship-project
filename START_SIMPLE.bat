@echo off
cls
echo ========================================
echo Medical Store Management System
echo Simple UI Version
echo ========================================
echo.

echo [1/2] Creating demo data...
python create_enhanced_demo_data.py >nul 2>&1

echo [2/2] Starting application...
echo.
echo ========================================
echo   MEDICAL STORE SYSTEM READY
echo ========================================
echo.
echo URL: http://localhost:5000
echo Username: admin
echo Password: admin123
echo.
echo Simple Features:
echo - Basic Navigation
echo - Medicine Management
echo - Sales Management
echo - Supplier Management
echo - Simple Reports
echo.
echo Press Ctrl+C to stop
echo ========================================
echo.

timeout /t 2 /nobreak >nul
start http://localhost:5000

python app_simple.py