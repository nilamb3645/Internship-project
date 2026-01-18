# MongoDB Installation Guide for Windows

## Step 1: Download MongoDB Community Server

1. Go to: https://www.mongodb.com/try/download/community
2. Select:
   - Version: Latest (7.0 or higher)
   - Platform: Windows
   - Package: MSI
3. Click "Download"

## Step 2: Install MongoDB

1. Run the downloaded MSI file
2. Choose "Complete" installation
3. Install MongoDB as a Service (recommended)
4. Install MongoDB Compass (optional GUI tool)

## Step 3: Verify Installation

1. Open Command Prompt as Administrator
2. Run: `mongod --version`
3. You should see MongoDB version information

## Step 4: Start MongoDB Service

### Method 1: Windows Services
1. Press Win + R, type "services.msc"
2. Find "MongoDB" service
3. Right-click and select "Start"

### Method 2: Command Line
```cmd
net start MongoDB
```

## Step 5: Verify MongoDB is Running

1. Open Command Prompt
2. Run: `mongo` or `mongosh` (for newer versions)
3. You should see MongoDB shell prompt

## Alternative: MongoDB Atlas (Cloud)

If you prefer cloud database:
1. Go to: https://www.mongodb.com/atlas
2. Create free account
3. Create cluster
4. Get connection string
5. Update MONGO_URI in app.py

## Troubleshooting

### Common Issues:

1. **Service won't start**
   - Run Command Prompt as Administrator
   - Try: `mongod --repair`

2. **Port 27017 in use**
   - Check if another MongoDB instance is running
   - Use different port: `mongod --port 27018`

3. **Permission denied**
   - Run as Administrator
   - Check MongoDB data directory permissions

### Default Paths:
- Installation: `C:\Program Files\MongoDB\Server\7.0\`
- Data: `C:\data\db\`
- Logs: `C:\data\log\`

## Quick Start Commands

```cmd
# Start MongoDB service
net start MongoDB

# Stop MongoDB service
net stop MongoDB

# Connect to MongoDB shell
mongo

# Show databases
show dbs

# Use medical_store database
use medical_store

# Show collections
show collections
```

## For Development

The Medical Store Management System will automatically create the required database and collections when you first run the application.

Default database name: `medical_store`

Collections created:
- users
- medicines
- suppliers
- sales