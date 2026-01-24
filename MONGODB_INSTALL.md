# MongoDB Installation Guide for Windows

## Step 1: Download MongoDB Community Server
1. Go to: https://www.mongodb.com/try/download/community
2. Select:
   - Version: Latest (7.0.x)
   - Platform: Windows
   - Package: MSI
3. Click "Download"

## Step 2: Install MongoDB
1. Run the downloaded .msi file
2. Choose "Complete" installation
3. Install as Windows Service (recommended)
4. Install MongoDB Compass (GUI tool)
5. Complete installation

## Step 3: Verify Installation
Open Command Prompt and run:
```cmd
mongod --version
```

## Step 4: Start MongoDB Service
```cmd
# Start MongoDB service
net start MongoDB

# Check if running
tasklist /fi "imagename eq mongod.exe"
```

## Step 5: Test Connection
```cmd
# Connect to MongoDB shell
mongosh
```

## Alternative: MongoDB Compass
1. Open MongoDB Compass
2. Connect to: mongodb://localhost:27017
3. Create database: medical_store

## Troubleshooting

### If MongoDB service won't start:
1. Open Services (services.msc)
2. Find "MongoDB" service
3. Right-click → Start

### If port 27017 is busy:
```cmd
netstat -ano | findstr :27017
taskkill /PID <PID_NUMBER> /F
```

### Manual MongoDB start:
```cmd
# Navigate to MongoDB bin folder
cd "C:\Program Files\MongoDB\Server\7.0\bin"

# Start MongoDB manually
mongod --dbpath "C:\data\db"
```

## Default Paths:
- Installation: `C:\Program Files\MongoDB\Server\7.0\`
- Data: `C:\data\db\`
- Logs: `C:\data\log\`

## Ready to Use!
Once MongoDB is running, use: `START_MONGODB.bat`