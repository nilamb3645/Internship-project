@echo off
chcp 65001 >nul
cls
echo ========================================
echo Medical Store Management System Pro
echo ========================================
echo.
echo Starting application with User Management...
echo.
echo Login at: http://localhost:5001
echo.
echo STEP 1: Initialize Admin User
echo Visit: http://localhost:5000/init_admin
echo.
echo STEP 2: Admin Login
echo Username: admin
echo Password: admin123
echo.
echo STEP 3: Create Users (Admin Dashboard)
echo Go to: User Management → Add User
echo.
echo Manager User:
echo Username: manager
echo Password: manager123
echo Role: Manager
echo.
echo Staff User:
echo Username: staff
echo Password: staff123
echo Role: Staff
echo.
echo USER ACCESS LEVELS:
echo ==================
echo ADMIN: Full system access, user management, all reports
echo MANAGER: Inventory, sales, purchases, reports, user management
echo STAFF: Basic inventory, sales only (limited access)
echo.
echo FEATURES:
echo - Role-based access control
echo - User activity logging
echo - Document generation (receipts, purchase orders)
echo - Advanced reports (sales, stock, tax)
echo - Professional UI with SaralWorks branding
echo.
echo Press Ctrl+C to stop
echo ========================================
echo.

timeout /t 5 /nobreak >nul
start http://localhost:5001

python app_attractive.py