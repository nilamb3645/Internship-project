import json
import os
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

# Create data directory
if not os.path.exists('data'):
    os.makedirs('data')

# Demo Users
users = [
    {
        'id': 1,
        'username': 'admin',
        'password': generate_password_hash('admin123'),
        'full_name': 'System Administrator',
        'email': 'admin@medicalstore.com',
        'role': 'admin',
        'status': 'active',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 2,
        'username': 'manager',
        'password': generate_password_hash('manager123'),
        'full_name': 'Store Manager',
        'email': 'manager@medicalstore.com',
        'role': 'manager',
        'status': 'active',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 3,
        'username': 'staff',
        'password': generate_password_hash('staff123'),
        'full_name': 'Store Staff',
        'email': 'staff@medicalstore.com',
        'role': 'staff',
        'status': 'active',
        'created_at': datetime.now().isoformat()
    }
]

# Demo Suppliers
suppliers = [
    {
        'id': 1,
        'name': 'MediCare Pharmaceuticals',
        'contact_person': 'Rajesh Kumar',
        'phone': '9876543210',
        'email': 'rajesh@medicare.com',
        'address': '123 Medical Street, Mumbai, Maharashtra - 400001',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 2,
        'name': 'HealthPlus Distributors',
        'contact_person': 'Priya Sharma',
        'phone': '9876543211',
        'email': 'priya@healthplus.com',
        'address': '456 Pharma Road, Delhi - 110001',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 3,
        'name': 'Global Meds Pvt Ltd',
        'contact_person': 'Amit Patel',
        'phone': '9876543212',
        'email': 'amit@globalmeds.com',
        'address': '789 Healthcare Avenue, Bangalore - 560001',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 4,
        'name': 'Wellness Pharma Solutions',
        'contact_person': 'Sneha Reddy',
        'phone': '9876543213',
        'email': 'sneha@wellness.com',
        'address': '321 Medicine Lane, Hyderabad - 500001',
        'created_at': datetime.now().isoformat()
    }
]

# Enhanced Demo Medicines with all new fields
medicines = [
    {
        'id': 1,
        'name': 'Paracetamol 500mg',
        'brand': 'Crocin',
        'category': 'Tablet',
        'manufacturer': 'GSK Pharmaceuticals',
        'batch_number': 'PCM001',
        'expiry_date': (datetime.now() + timedelta(days=365)).strftime('%Y-%m-%d'),
        'price': 5.00,
        'mrp': 6.00,
        'quantity': 500,
        'low_stock_threshold': 50,
        'supplier_id': '1',
        'gst_rate': 12.0,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 2,
        'name': 'Aspirin 75mg',
        'brand': 'Disprin',
        'category': 'Tablet',
        'manufacturer': 'Reckitt Benckiser',
        'batch_number': 'ASP001',
        'expiry_date': (datetime.now() + timedelta(days=400)).strftime('%Y-%m-%d'),
        'price': 8.50,
        'mrp': 10.00,
        'quantity': 300,
        'low_stock_threshold': 30,
        'supplier_id': '1',
        'gst_rate': 12.0,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 3,
        'name': 'Amoxicillin 250mg',
        'brand': 'Novamox',
        'category': 'Capsule',
        'manufacturer': 'Cipla Ltd',
        'batch_number': 'AMX001',
        'expiry_date': (datetime.now() + timedelta(days=300)).strftime('%Y-%m-%d'),
        'price': 15.00,
        'mrp': 18.00,
        'quantity': 200,
        'low_stock_threshold': 25,
        'supplier_id': '2',
        'gst_rate': 12.0,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 4,
        'name': 'Ibuprofen 400mg',
        'brand': 'Brufen',
        'category': 'Tablet',
        'manufacturer': 'Abbott Healthcare',
        'batch_number': 'IBU001',
        'expiry_date': (datetime.now() + timedelta(days=450)).strftime('%Y-%m-%d'),
        'price': 12.00,
        'mrp': 15.00,
        'quantity': 250,
        'low_stock_threshold': 30,
        'supplier_id': '2',
        'gst_rate': 12.0,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 5,
        'name': 'Cetirizine 10mg',
        'brand': 'Zyrtec',
        'category': 'Tablet',
        'manufacturer': 'UCB India',
        'batch_number': 'CET001',
        'expiry_date': (datetime.now() + timedelta(days=320)).strftime('%Y-%m-%d'),
        'price': 6.50,
        'mrp': 8.00,
        'quantity': 400,
        'low_stock_threshold': 40,
        'supplier_id': '3',
        'gst_rate': 12.0,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 6,
        'name': 'Omeprazole 20mg',
        'brand': 'Prilosec',
        'category': 'Capsule',
        'manufacturer': 'Dr. Reddy\'s Labs',
        'batch_number': 'OME001',
        'expiry_date': (datetime.now() + timedelta(days=280)).strftime('%Y-%m-%d'),
        'price': 18.00,
        'mrp': 22.00,
        'quantity': 150,
        'low_stock_threshold': 20,
        'supplier_id': '3',
        'gst_rate': 12.0,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 7,
        'name': 'Cough Syrup 100ml',
        'brand': 'Benadryl',
        'category': 'Syrup',
        'manufacturer': 'Johnson & Johnson',
        'batch_number': 'COU001',
        'expiry_date': (datetime.now() + timedelta(days=180)).strftime('%Y-%m-%d'),
        'price': 45.00,
        'mrp': 55.00,
        'quantity': 5,
        'low_stock_threshold': 10,
        'supplier_id': '2',
        'gst_rate': 18.0,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 8,
        'name': 'Insulin Injection 100IU',
        'brand': 'Humulin',
        'category': 'Injection',
        'manufacturer': 'Eli Lilly',
        'batch_number': 'INS001',
        'expiry_date': (datetime.now() + timedelta(days=90)).strftime('%Y-%m-%d'),
        'price': 350.00,
        'mrp': 400.00,
        'quantity': 25,
        'low_stock_threshold': 5,
        'supplier_id': '4',
        'gst_rate': 5.0,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 9,
        'name': 'Antiseptic Ointment 20g',
        'brand': 'Betadine',
        'category': 'Ointment',
        'manufacturer': 'Win-Medicare',
        'batch_number': 'ANT001',
        'expiry_date': (datetime.now() + timedelta(days=240)).strftime('%Y-%m-%d'),
        'price': 35.00,
        'mrp': 42.00,
        'quantity': 90,
        'low_stock_threshold': 15,
        'supplier_id': '4',
        'gst_rate': 18.0,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 10,
        'name': 'Eye Drops 10ml',
        'brand': 'Refresh',
        'category': 'Drops',
        'manufacturer': 'Allergan',
        'batch_number': 'EYE001',
        'expiry_date': (datetime.now() + timedelta(days=150)).strftime('%Y-%m-%d'),
        'price': 85.00,
        'mrp': 95.00,
        'quantity': 8,
        'low_stock_threshold': 12,
        'supplier_id': '1',
        'gst_rate': 12.0,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 11,
        'name': 'Vitamin D3 Powder 5g',
        'brand': 'Calcirol',
        'category': 'Powder',
        'manufacturer': 'Cadila Healthcare',
        'batch_number': 'VIT001',
        'expiry_date': (datetime.now() + timedelta(days=600)).strftime('%Y-%m-%d'),
        'price': 125.00,
        'mrp': 150.00,
        'quantity': 45,
        'low_stock_threshold': 10,
        'supplier_id': '3',
        'gst_rate': 12.0,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 12,
        'name': 'Expired Medicine Sample',
        'brand': 'TestBrand',
        'category': 'Tablet',
        'manufacturer': 'Test Pharma',
        'batch_number': 'EXP001',
        'expiry_date': (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'),
        'price': 10.00,
        'mrp': 12.00,
        'quantity': 20,
        'low_stock_threshold': 10,
        'supplier_id': '1',
        'gst_rate': 12.0,
        'created_at': datetime.now().isoformat()
    }
]

# Enhanced Demo Sales with GST
sales = [
    {
        'id': 1,
        'customer_name': 'Rahul Verma',
        'customer_phone': '9988776655',
        'items': [
            {'medicine_id': '1', 'medicine_name': 'Paracetamol 500mg', 'quantity': 10, 'price': 5.00, 'gst_rate': 12.0, 'gst_amount': 6.00, 'total': 56.00},
            {'medicine_id': '5', 'medicine_name': 'Cetirizine 10mg', 'quantity': 5, 'price': 6.50, 'gst_rate': 12.0, 'gst_amount': 3.90, 'total': 36.40}
        ],
        'subtotal': 82.50,
        'total_gst': 9.90,
        'discount': 0,
        'total_amount': 92.40,
        'date': (datetime.now() - timedelta(days=2)).isoformat(),
        'created_by': 1
    },
    {
        'id': 2,
        'customer_name': 'Anjali Singh',
        'customer_phone': '9988776656',
        'items': [
            {'medicine_id': '3', 'medicine_name': 'Amoxicillin 250mg', 'quantity': 15, 'price': 15.00, 'gst_rate': 12.0, 'gst_amount': 27.00, 'total': 252.00}
        ],
        'subtotal': 225.00,
        'total_gst': 27.00,
        'discount': 10.00,
        'total_amount': 242.00,
        'date': (datetime.now() - timedelta(days=1)).isoformat(),
        'created_by': 1
    },
    {
        'id': 3,
        'customer_name': 'Vikram Malhotra',
        'customer_phone': '9988776657',
        'items': [
            {'medicine_id': '4', 'medicine_name': 'Ibuprofen 400mg', 'quantity': 8, 'price': 12.00, 'gst_rate': 12.0, 'gst_amount': 11.52, 'total': 107.52},
            {'medicine_id': '8', 'medicine_name': 'Insulin Injection 100IU', 'quantity': 2, 'price': 350.00, 'gst_rate': 5.0, 'gst_amount': 35.00, 'total': 735.00}
        ],
        'subtotal': 796.00,
        'total_gst': 46.52,
        'discount': 20.00,
        'total_amount': 822.52,
        'date': datetime.now().isoformat(),
        'created_by': 1
    }
]

# Save all data
with open('data/users.json', 'w') as f:
    json.dump(users, f, indent=2)

with open('data/suppliers.json', 'w') as f:
    json.dump(suppliers, f, indent=2)

with open('data/medicines.json', 'w') as f:
    json.dump(medicines, f, indent=2)

with open('data/sales.json', 'w') as f:
    json.dump(sales, f, indent=2)

print("Enhanced demo data created successfully!")
print("\nDemo Data Summary:")
print(f"   - {len(users)} Users (Admin, Manager, Staff)")
print(f"   - {len(suppliers)} Suppliers")
print(f"   - {len(medicines)} Medicines (with categories, brands, GST)")
print(f"   - {len(sales)} Sales Transactions (with GST calculations)")
print("\nNew Features Added:")
print("   - Medicine categories (Tablet, Syrup, Injection, etc.)")
print("   - Brand and manufacturer information")
print("   - GST rates and calculations")
print("   - Low stock thresholds")
print("   - MRP tracking")
print("   - Expired medicine sample")
print("   - Near expiry medicines")
print("   - Role-based access control")
print("\nLogin Credentials:")
print("   Admin - Username: admin, Password: admin123")
print("   Manager - Username: manager, Password: manager123")
print("   Staff - Username: staff, Password: staff123")
print("\nRole Permissions:")
print("   Admin: Full access to all features")
print("   Manager: Access to reports, purchases, inventory")
print("   Staff: Basic access to sales and inventory")
print("\nRun: python app_enhanced.py")