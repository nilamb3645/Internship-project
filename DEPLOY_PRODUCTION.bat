@echo off
cls
echo ========================================
echo Medical Store Management System
echo PRODUCTION DEPLOYMENT
echo ========================================
echo.

echo [1/4] Installing production dependencies...
pip install -r requirements_production.txt
echo.

echo [2/4] Setting up production environment...
set FLASK_ENV=production
set SECRET_KEY=your-secret-key-here-change-this
echo.

echo [3/4] Initializing production database...
echo Database will be created automatically on first run
echo.

echo [4/4] Starting production server...
echo.
echo ========================================
echo PRODUCTION SERVER STARTING
echo ========================================
echo.
echo Server: http://localhost:8000
echo Database: SQLite (production_data/medical_store.db)
echo Login: admin / admin123
echo.
echo Features:
echo - SQLite Database (Production-ready)
echo - Secure Sessions
echo - Error Handling
echo - Performance Optimized
echo - Multi-threaded Server
echo.
echo Press Ctrl+C to stop server
echo ========================================
echo.

python app_production.py