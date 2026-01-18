@echo off
echo ========================================
echo Medical Store Management System
echo ========================================
echo.

echo Starting application (File-based version)...
echo No MongoDB required!
echo.

echo Creating admin user...
python -c "
import requests
import time
import threading

def create_admin():
    time.sleep(2)
    try:
        import urllib.request
        response = urllib.request.urlopen('http://localhost:5000/init_admin')
        print('Admin user created!')
    except:
        pass

threading.Thread(target=create_admin, daemon=True).start()
"

echo Application will open at: http://localhost:5000
echo Login: admin / admin123
echo.

python app_simple.py