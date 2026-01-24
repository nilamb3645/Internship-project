@echo off
cls
echo ========================================
echo Medical Store - Separated Architecture
echo ========================================
echo.
echo Installing required packages...
pip install flask flask-cors reportlab
echo.
echo Creating demo data...
python create_enhanced_demo_data.py
echo.
echo Initializing admin user...
curl -X POST http://localhost:5000/api/init_admin
echo.
echo ========================================
echo Starting Backend API Server (Port 5000)...
echo ========================================
start "Backend API" cmd /k "python backend_api.py"
echo.
timeout /t 3 /nobreak >nul
echo.
echo ========================================
echo Starting Frontend Server (Port 3000)...
echo ========================================
start "Frontend" cmd /k "python frontend_server.py"
echo.
timeout /t 2 /nobreak >nul
echo.
echo ========================================
echo Opening Application...
echo ========================================
echo Backend API: http://localhost:5000/api
echo Frontend UI: http://localhost:3000
echo.
echo Login Credentials:
echo Username: admin
echo Password: admin123
echo ========================================
start http://localhost:3000
echo.
echo Both servers are running in separate windows.
echo Close those windows to stop the servers.
pause