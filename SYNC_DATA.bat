@echo off
echo Syncing JSON data to MongoDB...
python sync_simple.py
echo.
echo Data sync completed!
echo Now you can use app.py with MongoDB
pause