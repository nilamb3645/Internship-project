@echo off
cls
echo ========================================
echo Medical Store Management System
echo ========================================
echo.
echo Creating demo data...
python create_demo_data.py
echo.
echo Starting application...
echo.
echo Login at: http://localhost:5000
echo Username: admin
echo Password: admin123
echo.
echo Press Ctrl+C to stop
echo ========================================
echo.

timeout /t 2 /nobreak >nul
start http://localhost:5000

python app_simple.py