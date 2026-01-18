@echo off
echo ========================================
echo Medical Store Management - Auto Installer
echo ========================================
echo.

echo Step 1: Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python not found! Please install Python 3.7+ from https://python.org
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
) else (
    echo Python found!
)

echo.
echo Step 2: Installing Python packages...
pip install Flask==2.3.3
pip install pymongo==4.5.0
pip install Flask-PyMongo==2.3.0
pip install bcrypt==4.0.1
pip install python-dotenv==1.0.0
pip install Werkzeug==2.3.7

echo.
echo Step 3: MongoDB installation check...
mongod --version >nul 2>&1
if %errorlevel% neq 0 (
    echo MongoDB not found! 
    echo Please download and install MongoDB Community Server from:
    echo https://www.mongodb.com/try/download/community
    echo.
    echo After installation, run this script again.
    pause
    exit /b 1
) else (
    echo MongoDB found!
)

echo.
echo Step 4: Starting MongoDB service...
net start MongoDB >nul 2>&1
if %errorlevel% neq 0 (
    echo Starting MongoDB manually...
    start /b mongod --dbpath=data
    timeout /t 3 >nul
)

echo.
echo Step 5: Creating admin user...
start /b python -c "
import requests
import time
time.sleep(2)
try:
    response = requests.get('http://localhost:5000/init_admin')
    print('Admin user created!')
except:
    print('Will create admin user after app starts')
"

echo.
echo Step 6: Starting application...
echo Application will open at: http://localhost:5000
echo Login: admin / admin123
echo.
python app.py

pause