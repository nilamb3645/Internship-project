@echo off
cls
color 0A
echo.
echo  ███╗   ███╗███████╗██████╗ ██╗ ██████╗ █████╗ ██╗         ███████╗████████╗ ██████╗ ██████╗ ███████╗
echo  ████╗ ████║██╔════╝██╔══██╗██║██╔════╝██╔══██╗██║         ██╔════╝╚══██╔══╝██╔═══██╗██╔══██╗██╔════╝
echo  ██╔████╔██║█████╗  ██║  ██║██║██║     ███████║██║         ███████╗   ██║   ██║   ██║██████╔╝█████╗  
echo  ██║╚██╔╝██║██╔══╝  ██║  ██║██║██║     ██╔══██║██║         ╚════██║   ██║   ██║   ██║██╔══██╗██╔══╝  
echo  ██║ ╚═╝ ██║███████╗██████╔╝██║╚██████╗██║  ██║███████╗    ███████║   ██║   ╚██████╔╝██║  ██║███████╗
echo  ╚═╝     ╚═╝╚══════╝╚═════╝ ╚═╝ ╚═════╝╚═╝  ╚═╝╚══════╝    ╚══════╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝╚══════╝
echo.
echo                            MongoDB Compass Integration Setup
echo                                    Version 1.0
echo.
echo ================================================================================
echo.

echo [1/6] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://python.org
    pause
    exit /b 1
)
echo ✓ Python is installed

echo.
echo [2/6] Checking MongoDB service...
sc query MongoDB >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  MongoDB service not found
    echo Please install MongoDB Community Server from:
    echo https://www.mongodb.com/try/download/community
    echo.
    echo After installation, MongoDB will run automatically as a service.
    pause
    exit /b 1
)

echo ✓ MongoDB service found
echo.

echo [3/6] Testing MongoDB connection...
python -c "from pymongo import MongoClient; client = MongoClient('mongodb://localhost:27017/'); client.admin.command('ping'); print('✓ MongoDB connection successful')" 2>nul
if %errorlevel% neq 0 (
    echo ❌ Cannot connect to MongoDB
    echo.
    echo Starting MongoDB service...
    net start MongoDB >nul 2>&1
    timeout /t 3 /nobreak >nul
    
    python -c "from pymongo import MongoClient; client = MongoClient('mongodb://localhost:27017/'); client.admin.command('ping'); print('✓ MongoDB connection successful')" 2>nul
    if %errorlevel% neq 0 (
        echo ❌ Still cannot connect to MongoDB
        echo Please check MongoDB installation and try again
        pause
        exit /b 1
    )
)

echo ✓ MongoDB is running and accessible

echo.
echo [4/6] Installing Python dependencies...
pip install flask flask-pymongo pymongo werkzeug python-dotenv >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Failed to install dependencies
    pause
    exit /b 1
)
echo ✓ Dependencies installed

echo.
echo [5/6] Setting up database with sample data...
python setup_mongodb.py
if %errorlevel% neq 0 (
    echo ❌ Database setup failed
    pause
    exit /b 1
)

echo.
echo [6/6] Final verification...
python -c "from pymongo import MongoClient; client = MongoClient('mongodb://localhost:27017/'); db = client['medical_store']; print(f'Collections: {db.list_collection_names()}')"

echo.
echo ================================================================================
echo                                🎉 SETUP COMPLETE! 🎉
echo ================================================================================
echo.
echo Your Medical Store Management System is now ready with MongoDB Compass integration!
echo.
echo 📊 MongoDB Compass Connection Details:
echo    Connection String: mongodb://localhost:27017
echo    Database Name: medical_store
echo.
echo 📁 Collections Created:
echo    ✓ users      (Admin login data)
echo    ✓ suppliers  (Supplier information)  
echo    ✓ medicines  (Medicine inventory)
echo    ✓ sales      (Sales transactions)
echo.
echo 🔑 Login Credentials:
echo    Username: admin
echo    Password: admin123
echo.
echo 🚀 Next Steps:
echo    1. Open MongoDB Compass
echo    2. Connect using: mongodb://localhost:27017
echo    3. Browse the 'medical_store' database
echo    4. Start Flask app: python app.py
echo    5. Visit: http://localhost:5000
echo.
echo 📖 For detailed guide, see: MONGODB_COMPASS_GUIDE.md
echo.
echo Press any key to start the Flask application...
pause >nul

echo.
echo Starting Flask application...
echo Visit: http://localhost:5000
echo.
python app.py