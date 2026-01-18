@echo off
cls
echo ========================================
echo Git Setup and Push to GitHub
echo ========================================
echo.

echo Step 1: Initializing Git Repository...
git init

echo Step 2: Adding all files...
git add .

echo Step 3: Creating initial commit...
git commit -m "Initial commit: Medical Store Management System with Purchase History and Profit Analysis"

echo.
echo ========================================
echo MANUAL STEPS REQUIRED:
echo ========================================
echo 1. Go to GitHub.com and create a new repository
echo 2. Copy the repository URL
echo 3. Run these commands:
echo.
echo    git remote add origin YOUR_REPO_URL
echo    git branch -M main
echo    git push -u origin main
echo.
echo Example:
echo    git remote add origin https://github.com/yourusername/medical-store.git
echo    git branch -M main
echo    git push -u origin main
echo.
echo ========================================
echo Your .gitignore file is ready!
echo Sensitive files will NOT be uploaded to GitHub.
echo ========================================
pause