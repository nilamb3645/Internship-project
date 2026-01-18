# 🚀 Complete Installation Guide - Medical Store Management System

## 📥 **STEP 1: Install Python (if not installed)**

### Download & Install Python:
1. Go to: **https://www.python.org/downloads/**
2. Download **Python 3.11** (latest stable)
3. **IMPORTANT**: Check "Add Python to PATH" during installation
4. Click "Install Now"

### Verify Python Installation:
```cmd
python --version
pip --version
```

---

## 📥 **STEP 2: Install MongoDB**

### Option A: Automatic Installation (Recommended)
```cmd
# Run this in project folder
install_mongodb.bat
```

### Option B: Manual Installation
1. Go to: **https://www.mongodb.com/try/download/community**
2. Select: **Windows x64, MSI Package**
3. Download and install
4. Choose "Complete" installation
5. Install as Windows Service

---

## 🚀 **STEP 3: Run the Application**

### Automatic Setup & Run:
```cmd
# Double-click this file or run in cmd
install_and_run.bat
```

### Manual Setup:
```cmd
# Install Python packages
pip install Flask pymongo Flask-PyMongo bcrypt python-dotenv Werkzeug

# Start MongoDB (if not running)
net start MongoDB

# Run application
python app.py
```

---

## 🌐 **STEP 4: Access the System**

1. **Open browser**: http://localhost:5000
2. **Initialize admin**: http://localhost:5000/init_admin
3. **Login with**:
   - Username: `admin`
   - Password: `admin123`

---

## 📋 **Quick Commands Summary**

```cmd
# 1. Install everything and run
install_and_run.bat

# 2. Or step by step:
install_mongodb.bat          # Install MongoDB
pip install -r requirements.txt  # Install Python packages
python app.py                # Run application
```

---

## ⚠️ **Troubleshooting**

### Python Issues:
- **"python not recognized"**: Reinstall Python with "Add to PATH" checked
- **Permission denied**: Run Command Prompt as Administrator

### MongoDB Issues:
- **Service won't start**: Run `mongod --repair` as Administrator
- **Port 27017 busy**: Restart computer or kill MongoDB processes

### Application Issues:
- **Port 5000 busy**: Change port in app.py to 5001
- **Module not found**: Run `pip install -r requirements.txt`

---

## 🎯 **Success Indicators**

✅ Python version shows (3.7+)  
✅ MongoDB service running  
✅ Flask app starts without errors  
✅ Browser opens login page  
✅ Can login with admin/admin123  

---

## 📞 **Need Help?**

If you encounter any issues:
1. Run Command Prompt as **Administrator**
2. Check Windows Firewall settings
3. Ensure antivirus isn't blocking downloads
4. Try manual installation steps

**The system will be fully functional after these steps!**