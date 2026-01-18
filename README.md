# Medical Store Management System

A comprehensive web-based Medical Store Management System built with Python Flask and MongoDB. This system helps pharmacy owners manage their daily operations efficiently with features like inventory management, sales tracking, supplier management, and automated reporting.

## 🚀 Features

### 🔐 Authentication
- Secure admin login/logout
- Password-based authentication
- Session management

### 💊 Medicine Management
- Add, edit, delete medicines
- Track batch numbers and expiry dates
- Automatic low stock alerts
- Expired medicine notifications
- Real-time inventory updates

### 📦 Stock Management
- Real-time stock tracking
- Automatic quantity updates after sales
- Low stock warnings (< 10 units)
- Expired medicine prevention in sales

### 🧾 Sales & Billing
- Create customer bills
- Multiple items per sale
- Automatic total calculation
- Sales history tracking
- Customer information storage

### 👥 Supplier Management
- Add and manage supplier details
- Contact information tracking
- Supplier-wise medicine association

### 📊 Reports
- Daily/Monthly sales reports
- Stock level reports
- Expired medicines report
- Low stock alerts
- Revenue analysis

## 🛠️ Technology Stack

- **Backend**: Python Flask
- **Database**: MongoDB
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Libraries**: PyMongo, Flask-PyMongo, Werkzeug, bcrypt

## 📋 Prerequisites

1. Python 3.7 or higher
2. MongoDB Community Server
3. pip (Python package manager)

## 🔧 Installation

### Step 1: Clone/Download the Project
Download or clone this project to your local machine.

### Step 2: Environment Setup
1. Copy `.env.example` to `.env`
2. Update the values in `.env` file as needed
3. **Never commit .env file to GitHub**

### Step 3: Install MongoDB
1. Download MongoDB Community Server from https://www.mongodb.com/try/download/community
2. Install MongoDB following the official installation guide
3. Start MongoDB service (usually runs on localhost:27017)

### Step 3: Install Python Dependencies
```bash
# Navigate to project directory
cd medical-store-management

# Install required packages
pip install -r requirements.txt
```

### Step 4: Run Setup Script (Windows)
```bash
setup.bat
```

### Step 5: Start the Application
```bash
python app.py
```

### Step 6: Initialize Admin User
1. Open browser and go to: http://localhost:5000/init_admin
2. This creates the default admin user

### Step 7: Login
1. Go to: http://localhost:5000
2. Login with:
   - Username: `admin`
   - Password: `admin123`

## 📱 Usage Guide

### Dashboard
- View system statistics
- Quick access to main features
- Recent sales overview
- Stock alerts

### Medicine Management
1. **Add Medicine**: Click "Add Medicine" and fill in details
2. **Edit Medicine**: Click edit icon in medicines list
3. **Delete Medicine**: Click delete icon (with confirmation)

### Sales Process
1. Click "New Sale" from dashboard or sales page
2. Enter customer information
3. Add medicines to sale (multiple items supported)
4. System automatically calculates totals
5. Complete sale to update inventory

### Supplier Management
1. Add suppliers with contact details
2. Associate medicines with suppliers
3. Track supplier information

### Reports
1. **Sales Report**: Filter by date range, view revenue
2. **Stock Report**: Monitor inventory levels, expired items

## 🗂️ Project Structure

```
medical-store-management/
│
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── setup.bat             # Windows setup script
├── README.md             # Project documentation
│
├── templates/            # HTML templates
│   ├── base.html         # Base template
│   ├── login.html        # Login page
│   ├── dashboard.html    # Dashboard
│   ├── medicines.html    # Medicine listing
│   ├── add_medicine.html # Add medicine form
│   ├── edit_medicine.html# Edit medicine form
│   ├── sales.html        # Sales listing
│   ├── new_sale.html     # New sale form
│   ├── suppliers.html    # Supplier listing
│   ├── add_supplier.html # Add supplier form
│   ├── edit_supplier.html# Edit supplier form
│   ├── reports.html      # Reports main page
│   ├── sales_report.html # Sales report
│   └── stock_report.html # Stock report
│
└── static/              # Static files
    ├── css/             # Custom CSS files
    └── js/              # Custom JavaScript files
```

## 🔒 Security Features

- Password hashing using Werkzeug
- Session-based authentication
- Login required decorators
- Input validation
- SQL injection prevention (NoSQL)

## 📊 Database Schema

### Collections:
1. **users**: Admin user credentials
2. **medicines**: Medicine inventory data
3. **suppliers**: Supplier information
4. **sales**: Sales transaction records

## 🚨 Important Notes

1. **MongoDB**: Ensure MongoDB is running before starting the application
2. **Default Credentials**: Change default admin password after first login
3. **Backup**: Regularly backup your MongoDB database
4. **Stock Alerts**: System alerts when stock < 10 units
5. **Expiry Check**: Expired medicines cannot be sold

## 🔧 Troubleshooting

### Common Issues:

1. **MongoDB Connection Error**
   - Ensure MongoDB service is running
   - Check if port 27017 is available

2. **Module Not Found Error**
   - Run: `pip install -r requirements.txt`

3. **Template Not Found**
   - Ensure all template files are in the templates/ directory

4. **Static Files Not Loading**
   - Check static/ directory structure

## 🎯 Future Enhancements

- [ ] PDF bill generation
- [ ] Excel report exports
- [ ] Email notifications
- [ ] Barcode scanning
- [ ] Multi-user support
- [ ] Backup/restore functionality
- [ ] Mobile responsive improvements

## 📞 Support

For support or questions about this project, please check the code comments and documentation.

## 📄 License

This project is created for educational purposes. Feel free to modify and use as needed.

---

**Medical Store Management System** - Streamlining pharmacy operations with modern technology.