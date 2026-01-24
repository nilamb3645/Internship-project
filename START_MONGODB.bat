@echo off
cls
echo ========================================
echo Medical Store Management System - MongoDB
echo ========================================
echo.
echo Installing required packages...
pip install pymongo reportlab
echo.
echo Checking MongoDB connection...
python -c "from pymongo import MongoClient; client = MongoClient('mongodb://localhost:27017/'); client.admin.command('ping'); print('MongoDB is running!')"
if errorlevel 1 (
    echo.
    echo ❌ MongoDB is not running!
    echo Please start MongoDB service first:
    echo 1. Open Command Prompt as Administrator
    echo 2. Run: net start MongoDB
    echo 3. Or start MongoDB Compass
    echo.
    pause
    exit /b 1
)
echo.
echo Creating MongoDB demo data...
python create_mongodb_demo.py
echo.
echo Starting MongoDB application...
echo.
echo Login at: http://localhost:5000
echo Username: admin
echo Password: admin123
echo.
echo MongoDB Features:
echo - Real database with collections
echo - Scalable data storage
echo - Professional database queries
echo - ObjectId-based relationships
echo - Indexed searches
echo - Transaction support
echo.
echo Press Ctrl+C to stop
echo ========================================
echo.

timeout /t 3 /nobreak >nul
start http://localhost:5000

python app_mongodb.py