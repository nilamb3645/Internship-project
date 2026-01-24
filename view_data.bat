@echo off
echo Setting up MongoDB data for Compass viewing...
python setup_mongodb.py
echo.
echo ✓ Data setup complete!
echo.
echo Now open MongoDB Compass:
echo 1. Connection: mongodb://localhost:27017
echo 2. Database: medical_store
echo 3. Browse collections: users, suppliers, medicines, sales
pause