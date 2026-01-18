@echo off
echo ========================================
echo Medical Store Management System Setup
echo ========================================
echo.

echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo Starting MongoDB (make sure MongoDB is installed)
echo Please ensure MongoDB is running on localhost:27017
echo.

echo Creating admin user...
echo Please visit http://localhost:5000/init_admin after starting the application
echo.

echo Setup complete!
echo.
echo To start the application:
echo 1. Make sure MongoDB is running
echo 2. Run: python app.py
echo 3. Open browser and go to: http://localhost:5000
echo 4. Login with: admin / admin123
echo.
pause