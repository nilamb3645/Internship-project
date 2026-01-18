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
        'role': 'admin',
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

# Demo Medicines
medicines = [
    {
        'id': 1,
        'name': 'Paracetamol 500mg',
        'batch_number': 'PCM001',
        'expiry_date': (datetime.now() + timedelta(days=365)).strftime('%Y-%m-%d'),
        'price': 5.00,
        'quantity': 500,
        'supplier_id': '1',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 2,
        'name': 'Aspirin 75mg',
        'batch_number': 'ASP001',
        'expiry_date': (datetime.now() + timedelta(days=400)).strftime('%Y-%m-%d'),
        'price': 8.50,
        'quantity': 300,
        'supplier_id': '1',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 3,
        'name': 'Amoxicillin 250mg',
        'batch_number': 'AMX001',
        'expiry_date': (datetime.now() + timedelta(days=300)).strftime('%Y-%m-%d'),
        'price': 15.00,
        'quantity': 200,
        'supplier_id': '2',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 4,
        'name': 'Ibuprofen 400mg',
        'batch_number': 'IBU001',
        'expiry_date': (datetime.now() + timedelta(days=450)).strftime('%Y-%m-%d'),
        'price': 12.00,
        'quantity': 250,
        'supplier_id': '2',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 5,
        'name': 'Cetirizine 10mg',
        'batch_number': 'CET001',
        'expiry_date': (datetime.now() + timedelta(days=320)).strftime('%Y-%m-%d'),
        'price': 6.50,
        'quantity': 400,
        'supplier_id': '3',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 6,
        'name': 'Omeprazole 20mg',
        'batch_number': 'OME001',
        'expiry_date': (datetime.now() + timedelta(days=280)).strftime('%Y-%m-%d'),
        'price': 18.00,
        'quantity': 150,
        'supplier_id': '3',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 7,
        'name': 'Metformin 500mg',
        'batch_number': 'MET001',
        'expiry_date': (datetime.now() + timedelta(days=500)).strftime('%Y-%m-%d'),
        'price': 10.00,
        'quantity': 350,
        'supplier_id': '4',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 8,
        'name': 'Atorvastatin 10mg',
        'batch_number': 'ATO001',
        'expiry_date': (datetime.now() + timedelta(days=380)).strftime('%Y-%m-%d'),
        'price': 22.00,
        'quantity': 180,
        'supplier_id': '4',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 9,
        'name': 'Vitamin D3 1000IU',
        'batch_number': 'VIT001',
        'expiry_date': (datetime.now() + timedelta(days=600)).strftime('%Y-%m-%d'),
        'price': 14.00,
        'quantity': 8,
        'supplier_id': '1',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 10,
        'name': 'Cough Syrup 100ml',
        'batch_number': 'COU001',
        'expiry_date': (datetime.now() + timedelta(days=180)).strftime('%Y-%m-%d'),
        'price': 45.00,
        'quantity': 5,
        'supplier_id': '2',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 11,
        'name': 'Multivitamin Tablets',
        'batch_number': 'MUL001',
        'expiry_date': (datetime.now() + timedelta(days=540)).strftime('%Y-%m-%d'),
        'price': 25.00,
        'quantity': 120,
        'supplier_id': '3',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 12,
        'name': 'Antacid Suspension',
        'batch_number': 'ANT001',
        'expiry_date': (datetime.now() + timedelta(days=240)).strftime('%Y-%m-%d'),
        'price': 35.00,
        'quantity': 90,
        'supplier_id': '4',
        'created_at': datetime.now().isoformat()
    }
]

# Demo Sales
sales = [
    {
        'id': 1,
        'customer_name': 'Rahul Verma',
        'customer_phone': '9988776655',
        'items': [
            {'medicine_id': '1', 'medicine_name': 'Paracetamol 500mg', 'quantity': 10, 'price': 5.00, 'total': 50.00},
            {'medicine_id': '5', 'medicine_name': 'Cetirizine 10mg', 'quantity': 5, 'price': 6.50, 'total': 32.50}
        ],
        'total_amount': 82.50,
        'date': (datetime.now() - timedelta(days=2)).isoformat(),
        'created_by': 1
    },
    {
        'id': 2,
        'customer_name': 'Anjali Singh',
        'customer_phone': '9988776656',
        'items': [
            {'medicine_id': '3', 'medicine_name': 'Amoxicillin 250mg', 'quantity': 15, 'price': 15.00, 'total': 225.00}
        ],
        'total_amount': 225.00,
        'date': (datetime.now() - timedelta(days=1)).isoformat(),
        'created_by': 1
    },
    {
        'id': 3,
        'customer_name': 'Vikram Malhotra',
        'customer_phone': '9988776657',
        'items': [
            {'medicine_id': '4', 'medicine_name': 'Ibuprofen 400mg', 'quantity': 8, 'price': 12.00, 'total': 96.00},
            {'medicine_id': '11', 'medicine_name': 'Multivitamin Tablets', 'quantity': 2, 'price': 25.00, 'total': 50.00}
        ],
        'total_amount': 146.00,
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

print("Demo data created successfully!")
print("\nDemo Data Summary:")
print(f"   - {len(users)} Admin User")
print(f"   - {len(suppliers)} Suppliers")
print(f"   - {len(medicines)} Medicines")
print(f"   - {len(sales)} Sales Transactions")
print("\nLogin Credentials:")
print("   Username: admin")
print("   Password: admin123")
print("\nRun: python app_simple.py")