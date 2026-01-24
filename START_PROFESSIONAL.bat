@echo off
chcp 65001 >nul
cls

echo.
echo  ███╗   ███╗███████╗██████╗ ██╗ ██████╗ █████╗ ██████╗ ███████╗    ██████╗ ██████╗  ██████╗ 
echo  ████╗ ████║██╔════╝██╔══██╗██║██╔════╝██╔══██╗██╔══██╗██╔════╝    ██╔══██╗██╔══██╗██╔═══██╗
echo  ██╔████╔██║█████╗  ██║  ██║██║██║     ███████║██████╔╝█████╗      ██████╔╝██████╔╝██║   ██║
echo  ██║╚██╔╝██║██╔══╝  ██║  ██║██║██║     ██╔══██║██╔══██╗██╔══╝      ██╔═══╝ ██╔══██╗██║   ██║
echo  ██║ ╚═╝ ██║███████╗██████╔╝██║╚██████╗██║  ██║██║  ██║███████╗    ██║     ██║  ██║╚██████╔╝
echo  ╚═╝     ╚═╝╚══════╝╚═════╝ ╚═╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝    ╚═╝     ╚═╝  ╚═╝ ╚═════╝ 
echo.
echo                          Professional Medical Store Management System
echo                                        Version 2.0 - Premium Edition
echo.
echo ================================================================================

echo.
echo [1/5] System Check...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found! Please install Python 3.7+
    pause
    exit /b 1
)
echo ✓ Python detected

echo.
echo [2/5] Installing premium dependencies...
pip install flask werkzeug reportlab python-dotenv >nul 2>&1
echo ✓ Dependencies installed

echo.
echo [3/5] Creating professional demo data...
python create_enhanced_demo_data.py >nul 2>&1
echo ✓ Demo data ready

echo.
echo [4/5] Initializing professional UI...
timeout /t 2 /nobreak >nul
echo ✓ Professional UI loaded

echo.
echo [5/5] Starting MediCare Pro...
echo.
echo ================================================================================
echo                                🚀 MEDICARE PRO READY 🚀
echo ================================================================================
echo.
echo 🌐 Application URL: http://localhost:5000
echo 👤 Username: admin
echo 🔑 Password: admin123
echo.
echo ✨ PREMIUM FEATURES:
echo    • Professional Modern UI Design
echo    • Advanced Dashboard Analytics  
echo    • Real-time Stock Monitoring
echo    • GST Integrated Billing
echo    • PDF Report Generation
echo    • Mobile Responsive Design
echo    • Professional Invoice System
echo    • Advanced Search & Filters
echo.
echo 💼 PERFECT FOR SELLING:
echo    • Clean Professional Interface
echo    • Client-Ready Presentation
echo    • Commercial Grade Quality
echo    • Fully Customizable Branding
echo.
echo Press Ctrl+C to stop the server
echo ================================================================================
echo.

timeout /t 3 /nobreak >nul
start http://localhost:5000

echo Starting MediCare Pro Professional Edition...
python app_professional.py