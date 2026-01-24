# MongoDB Compass Setup Guide
# Medical Store Management System

## 📋 Prerequisites

1. **MongoDB Community Server** - Download from: https://www.mongodb.com/try/download/community
2. **MongoDB Compass** - Download from: https://www.mongodb.com/try/download/compass

## 🚀 Quick Setup

### Step 1: Install MongoDB
1. Download MongoDB Community Server
2. Install with default settings
3. MongoDB will run as a Windows service automatically

### Step 2: Install MongoDB Compass
1. Download MongoDB Compass (GUI tool)
2. Install with default settings

### Step 3: Setup Database
Run the setup script:
```bash
setup_mongodb.bat
```

## 🔗 MongoDB Compass Connection

### Connection Details:
- **Host**: localhost
- **Port**: 27017
- **Connection String**: `mongodb://localhost:27017`

### Steps to Connect:
1. Open MongoDB Compass
2. In the connection string field, enter: `mongodb://localhost:27017`
3. Click "Connect"
4. You should see the `medical_store` database

## 📊 Database Structure

### Database: `medical_store`

#### Collections:

1. **users**
   - Admin login credentials
   - Fields: username, password, role, created_at

2. **suppliers**
   - Supplier information
   - Fields: name, contact_person, phone, email, address, created_at

3. **medicines**
   - Medicine inventory
   - Fields: name, batch_number, expiry_date, price, quantity, supplier_id, created_at

4. **sales**
   - Sales transactions
   - Fields: customer_name, customer_phone, items[], total_amount, date, created_by

## 🔍 Viewing Data in Compass

### To Browse Collections:
1. Connect to MongoDB Compass
2. Click on `medical_store` database
3. Click on any collection (users, suppliers, medicines, sales)
4. View documents in the collection

### Sample Queries in Compass:

#### Find Low Stock Medicines:
```json
{ "quantity": { "$lt": 10 } }
```

#### Find Expired Medicines:
```json
{ "expiry_date": { "$lt": "2024-12-01" } }
```

#### Find Recent Sales:
```json
{ "date": { "$gte": "2024-01-01" } }
```

## 🛠️ Troubleshooting

### MongoDB Not Starting:
1. Open Services (Win + R → services.msc)
2. Find "MongoDB" service
3. Right-click → Start

### Connection Failed:
1. Check if MongoDB service is running
2. Verify port 27017 is not blocked
3. Try connection string: `mongodb://127.0.0.1:27017`

### Database Not Showing:
1. Run `setup_mongodb.bat` to create sample data
2. Refresh MongoDB Compass
3. Check if Flask app has been run at least once

## 📱 Using with Flask App

### Start Application:
```bash
python app.py
```

### Initialize Admin (if needed):
Visit: http://localhost:5000/init_admin

### Login Credentials:
- Username: `admin`
- Password: `admin123`

## 🔄 Real-time Data Updates

When you use the Flask application:
- Add medicines → Updates `medicines` collection
- Make sales → Updates `sales` collection and reduces medicine quantity
- Add suppliers → Updates `suppliers` collection

You can see these changes in real-time by refreshing MongoDB Compass.

## 📈 Monitoring Your Data

### Key Metrics to Monitor:
1. **Low Stock**: Medicines with quantity < 10
2. **Expired Items**: Medicines past expiry date
3. **Sales Trends**: Daily/monthly sales data
4. **Supplier Performance**: Medicines by supplier

### Compass Features:
- **Documents View**: See individual records
- **Schema View**: Understand data structure
- **Explain Plan**: Optimize queries
- **Indexes**: Improve query performance

## 🔒 Security Notes

1. This setup is for development/local use
2. For production, enable authentication
3. Use environment variables for sensitive data
4. Regular database backups recommended

## 📞 Support

If you encounter issues:
1. Check MongoDB service status
2. Verify connection string
3. Ensure port 27017 is available
4. Check Windows Firewall settings

---

**Happy Coding! 🚀**