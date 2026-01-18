# 🏥 Medical Store Management System - Complete Functionality Guide

## 🚀 How to Run the Project

### Quick Start:
```bash
# Double-click this file:
run_simple.bat

# Or run manually:
python app_simple.py
```

Then open browser: **http://localhost:5000**

---

## 🔑 Login Credentials
- **Username**: `admin`
- **Password**: `admin123`

---

## 📋 Complete Feature Explanation

### 1. 🔐 **Authentication System**

**How it works:**
- Admin logs in with username/password
- Password is hashed using Werkzeug security
- Session is created to track logged-in user
- All pages require login (protected routes)

**Features:**
- ✅ Secure login
- ✅ Password hashing
- ✅ Session management
- ✅ Logout functionality

---

### 2. 📊 **Dashboard** (Main Screen After Login)

**What you see:**
- **4 Statistics Cards:**
  - Total Medicines in inventory
  - Low Stock Items (< 10 units)
  - Expired Medicines
  - Today's Sales

- **Quick Actions Buttons:**
  - Add Medicine
  - New Sale
  - Add Supplier
  - Stock Report

- **Recent Sales Table:**
  - Last 5 sales transactions
  - Customer name, items, total amount

- **Alert Section:**
  - Warnings for low stock
  - Warnings for expired medicines

**How it works:**
- Counts all medicines from database
- Checks stock levels and expiry dates
- Shows recent sales history
- Provides quick navigation

---

### 3. 💊 **Medicine Management**

#### **View All Medicines**
- Lists all medicines in a searchable table
- Shows: Name, Batch, Expiry, Price, Quantity, Status
- Color-coded badges:
  - 🟢 Green: Good stock (50+ units)
  - 🟡 Yellow: Medium stock (10-49 units)
  - 🔴 Red: Low stock (< 10 units)

#### **Add Medicine**
**Fields:**
- Medicine Name
- Batch Number
- Expiry Date
- Price per Unit
- Quantity
- Supplier (dropdown)

**Validation:**
- All fields required
- Price must be > 0
- Quantity must be > 0
- Expiry date must be future date

**How it works:**
1. Fill the form
2. Select supplier from dropdown
3. Click "Save Medicine"
4. Medicine added to inventory
5. Redirects to medicines list

#### **Edit Medicine**
- Update any medicine details
- Shows current values in form
- Same validation as add
- Updates inventory

#### **Delete Medicine**
- Click delete button
- Confirmation popup
- Removes from inventory

---

### 4. 🛒 **Sales & Billing System**

#### **View Sales History**
- Lists all past sales
- Shows: Date, Customer, Phone, Items, Total
- Click "items" to see sale details in popup
- Print button for each sale

#### **Create New Sale**

**Step-by-step process:**

1. **Enter Customer Info:**
   - Customer Name (required)
   - Phone Number (optional)

2. **Add Items to Sale:**
   - Select medicine from dropdown
   - Enter quantity
   - System shows available stock
   - Click "Add Item" for more medicines

3. **Automatic Calculations:**
   - Item total = Price × Quantity
   - Grand total = Sum of all items
   - Real-time updates

4. **Stock Validation:**
   - Checks if enough stock available
   - Prevents selling expired medicines
   - Shows error if stock insufficient

5. **Complete Sale:**
   - Click "Complete Sale"
   - Stock automatically reduced
   - Sale saved to history
   - Customer gets receipt

**How it works:**
- Multi-item sale support
- Real-time price calculation
- Automatic stock deduction
- Prevents overselling
- Tracks customer information

---

### 5. 🚚 **Supplier Management**

#### **View Suppliers**
- Lists all suppliers
- Shows: Company, Contact Person, Phone, Email, Address

#### **Add Supplier**
**Fields:**
- Company Name
- Contact Person
- Phone Number
- Email (optional)
- Address

**How it works:**
- Stores supplier information
- Links suppliers to medicines
- Easy contact management

#### **Edit/Delete Supplier**
- Update supplier details
- Remove suppliers (with confirmation)

---

### 6. 📈 **Reports Module**

#### **Sales Report**
**Features:**
- Date range filter (start date to end date)
- Shows all sales in period
- Statistics:
  - Total number of sales
  - Total revenue
  - Average sale value
  - Number of days

**How to use:**
1. Select start date
2. Select end date
3. Click "Filter Report"
4. View detailed sales data

**What you see:**
- Each sale with customer details
- Items sold in each transaction
- Total revenue for period
- Exportable data

#### **Stock Report**
**Features:**
- Complete inventory overview
- 4 Statistics:
  - Total medicines
  - Low stock count
  - Expired medicines count
  - Good stock count

**Alert Sections:**
- 🔴 Expired Medicines Table
- 🟡 Low Stock Medicines Table

**Complete Stock Table:**
- All medicines with current status
- Stock value calculation
- Color-coded status badges

**How it works:**
- Real-time inventory check
- Automatic expiry detection
- Stock level monitoring
- Value calculation

---

## 🔄 **How Data Flows in the System**

### **Adding Medicine Flow:**
```
User fills form → Validation → Save to database → Update inventory → Show success message
```

### **Making Sale Flow:**
```
Select customer → Add items → Check stock → Validate expiry → Calculate total → 
Deduct stock → Save sale → Show receipt
```

### **Stock Management Flow:**
```
Medicine added (+stock) → Sale made (-stock) → Low stock alert → Reorder needed
```

---

## 💾 **Data Storage**

**File-based Database (No MongoDB needed):**
- All data stored in `data/` folder as JSON files
- Files created:
  - `users.json` - Admin accounts
  - `medicines.json` - Medicine inventory
  - `suppliers.json` - Supplier information
  - `sales.json` - Sales transactions

**Advantages:**
- ✅ No database installation needed
- ✅ Easy to backup (copy data folder)
- ✅ Human-readable format
- ✅ Works immediately

---

## 🎯 **Key Business Logic**

### **Stock Management:**
- When medicine added: Stock increases
- When sale made: Stock decreases automatically
- Alert when stock < 10 units
- Prevent selling if stock = 0

### **Expiry Management:**
- System checks expiry date
- Cannot sell expired medicines
- Dashboard shows expired count
- Reports highlight expired items

### **Sales Validation:**
- Check stock availability
- Check expiry date
- Validate quantity
- Calculate totals automatically

---

## 🎨 **User Interface Features**

### **Professional Design:**
- Bootstrap 5 framework
- Gradient color schemes
- Responsive layout
- Icon integration (Font Awesome)

### **Interactive Elements:**
- Searchable tables (DataTables)
- Modal popups for details
- Form validation
- Alert notifications
- Confirmation dialogs

### **Navigation:**
- Sidebar menu
- Quick action buttons
- Breadcrumb navigation
- Back buttons

---

## 🔒 **Security Features**

1. **Password Security:**
   - Passwords hashed (not stored as plain text)
   - Werkzeug security library

2. **Session Management:**
   - Login required for all pages
   - Auto logout on session expire
   - Secure session cookies

3. **Input Validation:**
   - Form validation
   - Data type checking
   - SQL injection prevention

---

## 📱 **Page-by-Page Breakdown**

| Page | URL | Purpose |
|------|-----|---------|
| Login | `/login` | Admin authentication |
| Dashboard | `/dashboard` | Overview & statistics |
| Medicines | `/medicines` | View all medicines |
| Add Medicine | `/add_medicine` | Add new medicine |
| Edit Medicine | `/edit_medicine/<id>` | Update medicine |
| Sales | `/sales` | View sales history |
| New Sale | `/new_sale` | Create new sale |
| Suppliers | `/suppliers` | View all suppliers |
| Add Supplier | `/add_supplier` | Add new supplier |
| Reports | `/reports` | Reports dashboard |
| Sales Report | `/sales_report` | Sales analytics |
| Stock Report | `/stock_report` | Inventory report |

---

## ✅ **Testing the System**

### **Test Scenario 1: Add Medicine**
1. Login
2. Click "Add Medicine"
3. Fill: Name="Paracetamol", Batch="B001", Expiry="2025-12-31", Price=10, Quantity=100
4. Select supplier
5. Save
6. ✅ Medicine appears in list

### **Test Scenario 2: Make Sale**
1. Click "New Sale"
2. Enter customer: "John Doe"
3. Select medicine: "Paracetamol"
4. Quantity: 5
5. Complete sale
6. ✅ Stock reduced to 95
7. ✅ Sale appears in history

### **Test Scenario 3: View Reports**
1. Go to Stock Report
2. ✅ See all medicines
3. ✅ See low stock alerts
4. Go to Sales Report
5. ✅ See revenue data

---

## 🎉 **Success Indicators**

After running, you should be able to:
- ✅ Login successfully
- ✅ See dashboard with statistics
- ✅ Add medicines to inventory
- ✅ Add suppliers
- ✅ Make sales transactions
- ✅ View sales history
- ✅ Generate reports
- ✅ See alerts for low stock
- ✅ Track inventory in real-time

---

## 🔧 **Troubleshooting**

**Can't login?**
- Visit: http://localhost:5000/init_admin
- Creates admin user automatically

**Data not saving?**
- Check `data/` folder exists
- Check file permissions

**Page not loading?**
- Ensure Flask is running
- Check port 5000 is free
- Look for errors in console

---

## 📞 **Support**

If you need help:
1. Check error messages in console
2. Verify all files are present
3. Ensure Python packages installed
4. Restart the application

---

**🎯 Your Medical Store Management System is now fully functional and ready to use!**