@echo off
chcp 65001 >nul
cls
echo ========================================
echo Medical Store Management System Pro
echo ========================================
echo.
echo Installing required packages...
pip install reportlab flask-pymongo python-dotenv
echo.
echo Creating enhanced demo data...
python create_enhanced_demo_data.py
echo.
echo Starting enhanced application...
echo.
echo Login at: http://localhost:5000
echo Username: admin
echo Password: admin123
echo.
echo New Features:
echo - Medicine Search by Name/Brand/Category
echo - Professional UI with SaralWorks branding
echo - GST Calculations in billing
echo - Enhanced categories and manufacturers
echo - Expiry management alerts
echo - Low stock thresholds
echo - PDF Reports Download
echo - Print Functionality
echo.
echo Press Ctrl+C to stop
echo ========================================
echo.

timeout /t 3 /nobreak >nul
start http://localhost:5000

python app_enhanced.py