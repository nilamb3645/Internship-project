@echo off
echo ========================================
echo Starting Medical Store Management System
echo ========================================
echo.

echo Checking MongoDB connection...
echo Please ensure MongoDB is running on localhost:27017
echo.

echo Starting Flask application...
echo Application will be available at: http://localhost:5000
echo.
echo Default login credentials:
echo Username: admin
echo Password: admin123
echo.
echo Press Ctrl+C to stop the application
echo.

python app.py