@echo off
cls
echo ========================================
echo MongoDB Setup for Medical Store System
echo ========================================
echo.

echo Checking MongoDB connection...
python -c "from pymongo import MongoClient; client = MongoClient('mongodb://localhost:27017/'); client.admin.command('ping'); print('MongoDB is running!')" 2>nul
if %errorlevel% neq 0 (
    echo ❌ MongoDB is not running!
    echo.
    echo Please start MongoDB first:
    echo 1. Open Services (services.msc)
    echo 2. Find "MongoDB" service
    echo 3. Start the service
    echo.
    echo Or start MongoDB manually:
    echo mongod --dbpath "C:\data\db"
    echo.
    pause
    exit /b 1
)

echo ✓ MongoDB is running
echo.

echo Installing required Python packages...
pip install pymongo werkzeug
echo.

echo Setting up database with sample data...
python setup_mongodb.py
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo MongoDB Compass Connection:
echo - Connection String: mongodb://localhost:27017
echo - Database Name: medical_store
echo.
echo Collections:
echo - users (Admin credentials)
echo - suppliers (Supplier data)
echo - medicines (Medicine inventory)
echo - sales (Sales records)
echo.
echo You can now:
echo 1. Open MongoDB Compass
echo 2. Connect to: mongodb://localhost:27017
echo 3. Browse the 'medical_store' database
echo 4. Start your Flask app: python app.py
echo.
pause