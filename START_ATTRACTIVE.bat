@echo off
cls
echo.
echo  ███╗   ███╗███████╗██████╗ ██╗ ██████╗ █████╗ ██████╗ ███████╗    ██████╗ ██████╗  ██████╗ 
echo  ████╗ ████║██╔════╝██╔══██╗██║██╔════╝██╔══██╗██╔══██╗██╔════╝    ██╔══██╗██╔══██╗██╔═══██╗
echo  ██╔████╔██║█████╗  ██║  ██║██║██║     ███████║██████╔╝█████╗      ██████╔╝██████╔╝██║   ██║
echo  ██║╚██╔╝██║██╔══╝  ██║  ██║██║██║     ██╔══██║██╔══██╗██╔══╝      ██╔═══╝ ██╔══██╗██║   ██║
echo  ██║ ╚═╝ ██║███████╗██████╔╝██║╚██████╗██║  ██║██║  ██║███████╗    ██║     ██║  ██║╚██████╔╝
echo  ╚═╝     ╚═╝╚══════╝╚═════╝ ╚═╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝    ╚═╝     ╚═╝  ╚═╝ ╚═════╝ 
echo.
echo                          Attractive Medical Store Management System
echo                                        Premium Edition
echo.
echo ================================================================================

echo.
echo [1/2] Creating demo data...
python create_enhanced_demo_data.py >nul 2>&1

echo [2/2] Starting attractive application...
echo.
echo ================================================================================
echo                                🎨 ATTRACTIVE UI READY 🎨
echo ================================================================================
echo.
echo 🌐 Application URL: http://localhost:5000
echo 👤 Username: admin
echo 🔑 Password: admin123
echo.
echo ✨ ATTRACTIVE FEATURES:
echo    • Modern Glassmorphism Design
echo    • Gradient Backgrounds & Effects
echo    • Smooth Animations & Transitions
echo    • Professional Color Scheme
echo    • Interactive Elements
echo    • Mobile Responsive Design
echo    • Beautiful Login Page
echo    • Animated Dashboard Cards
echo.
echo Press Ctrl+C to stop the server
echo ================================================================================
echo.

timeout /t 3 /nobreak >nul
start http://localhost:5000

echo Starting MediCare Pro Attractive Edition...
python app_attractive.py