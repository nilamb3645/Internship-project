from pymongo import MongoClient
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import random

# MongoDB Configuration
MONGO_URI = "mongodb://localhost:27017/"
DATABASE_NAME = "medical_store"

try:
    client = MongoClient(MONGO_URI)
    db = client[DATABASE_NAME]
    
    # Test connection
    client.admin.command('ping')
    print("MongoDB connected successfully!")
    
    # Clear existing data
    print("Clearing existing data...")
    db.users.delete_many({})
    db.suppliers.delete_many({})
    db.medicines.delete_many({})
    db.purchases.delete_many({})
    db.sales.delete_many({})
    
    # Create admin user
    print("👤 Creating admin user...")
    admin_user = {
        'username': 'admin',
        'password': generate_password_hash('admin123'),
        'role': 'admin',
        'created_at': datetime.now()
    }
    admin_id = db.users.insert_one(admin_user).inserted_id
    
    # Create suppliers
    print("🚚 Creating suppliers...")
    suppliers_data = [
        {
            'name': 'MediCorp Pharmaceuticals',
            'contact_person': 'Rajesh Kumar',
            'phone': '+91-9876543210',
            'email': 'rajesh@medicorp.com',
            'address': 'Plot 123, Industrial Area, Delhi - 110001',
            'created_at': datetime.now()
        },
        {
            'name': 'HealthPlus Distributors',
            'contact_person': 'Priya Sharma',
            'phone': '+91-9876543211',
            'email': 'priya@healthplus.com',
            'address': '45, Medical Complex, Mumbai - 400001',
            'created_at': datetime.now()
        },
        {
            'name': 'Global Pharma Solutions',
            'contact_person': 'Amit Singh',
            'phone': '+91-9876543212',
            'email': 'amit@globalpharma.com',
            'address': '78, Pharma Street, Bangalore - 560001',
            'created_at': datetime.now()
        }
    ]
    supplier_ids = db.suppliers.insert_many(suppliers_data).inserted_ids
    
    # Create medicines
    print("💊 Creating medicines...")
    medicines_data = [
        {
            'name': 'Paracetamol 500mg',
            'brand': 'Crocin',
            'category': 'Tablet',
            'manufacturer': 'GSK',
            'batch_number': 'PCM001',
            'expiry_date': '2025-12-31',
            'price': 12.50,
            'purchase_price': 8.50,
            'mrp': 15.00,
            'quantity': 500,
            'low_stock_threshold': 50,
            'supplier_id': str(supplier_ids[0]),
            'gst_rate': 12.0,
            'created_at': datetime.now()
        },
        {
            'name': 'Amoxicillin 250mg',
            'brand': 'Amoxil',
            'category': 'Capsule',
            'manufacturer': 'Cipla',
            'batch_number': 'AMX001',
            'expiry_date': '2025-06-30',
            'price': 65.00,
            'purchase_price': 45.00,
            'mrp': 75.00,
            'quantity': 200,
            'low_stock_threshold': 25,
            'supplier_id': str(supplier_ids[1]),
            'gst_rate': 12.0,
            'created_at': datetime.now()
        },
        {
            'name': 'Cough Syrup',
            'brand': 'Benadryl',
            'category': 'Syrup',
            'manufacturer': 'Johnson & Johnson',
            'batch_number': 'CS001',
            'expiry_date': '2024-12-31',
            'price': 85.00,
            'purchase_price': 60.00,
            'mrp': 95.00,
            'quantity': 150,
            'low_stock_threshold': 20,
            'supplier_id': str(supplier_ids[0]),
            'gst_rate': 18.0,
            'created_at': datetime.now()
        },
        {
            'name': 'Aspirin 75mg',
            'brand': 'Disprin',
            'category': 'Tablet',
            'manufacturer': 'Reckitt Benckiser',
            'batch_number': 'ASP001',
            'expiry_date': '2025-09-30',
            'price': 8.00,
            'purchase_price': 5.50,
            'mrp': 10.00,
            'quantity': 800,
            'low_stock_threshold': 100,
            'supplier_id': str(supplier_ids[2]),
            'gst_rate': 12.0,
            'created_at': datetime.now()
        },
        {
            'name': 'Vitamin D3 Tablets',
            'brand': 'Calcirol',
            'category': 'Tablet',
            'manufacturer': 'Cadila Healthcare',
            'batch_number': 'VD3001',
            'expiry_date': '2025-03-31',
            'price': 120.00,
            'purchase_price': 85.00,
            'mrp': 140.00,
            'quantity': 100,
            'low_stock_threshold': 15,
            'supplier_id': str(supplier_ids[1]),
            'gst_rate': 5.0,
            'created_at': datetime.now()
        }
    ]
    medicine_ids = db.medicines.insert_many(medicines_data).inserted_ids
    
    # Create purchase records
    print("🛒 Creating purchase records...")
    purchases_data = [
        {
            'supplier_id': str(supplier_ids[0]),
            'medicine_id': str(medicine_ids[0]),
            'quantity': 100,
            'purchase_price': 8.50,
            'total_cost': 850.00,
            'date': '2024-01-15',
            'invoice_number': 'INV-001',
            'created_at': datetime.now(),
            'created_by': str(admin_id)
        },
        {
            'supplier_id': str(supplier_ids[1]),
            'medicine_id': str(medicine_ids[1]),
            'quantity': 50,
            'purchase_price': 45.00,
            'total_cost': 2250.00,
            'date': '2024-01-20',
            'invoice_number': 'INV-002',
            'created_at': datetime.now(),
            'created_by': str(admin_id)
        },
        {
            'supplier_id': str(supplier_ids[0]),
            'medicine_id': str(medicine_ids[2]),
            'quantity': 75,
            'purchase_price': 60.00,
            'total_cost': 4500.00,
            'date': '2024-02-01',
            'invoice_number': 'INV-003',
            'created_at': datetime.now(),
            'created_by': str(admin_id)
        }
    ]
    db.purchases.insert_many(purchases_data)
    
    # Create sample sales
    print("💰 Creating sample sales...")
    sales_data = [
        {
            'customer_name': 'Rohit Sharma',
            'customer_phone': '+91-9876543220',
            'items': [
                {
                    'medicine_id': str(medicine_ids[0]),
                    'medicine_name': 'Paracetamol 500mg',
                    'quantity': 2,
                    'price': 12.50,
                    'gst_rate': 12.0,
                    'gst_amount': 3.00,
                    'total': 28.00
                }
            ],
            'subtotal': 25.00,
            'total_gst': 3.00,
            'discount': 0.00,
            'total_amount': 28.00,
            'date': datetime.now().isoformat(),
            'created_by': str(admin_id)
        },
        {
            'customer_name': 'Priya Patel',
            'customer_phone': '+91-9876543221',
            'items': [
                {
                    'medicine_id': str(medicine_ids[1]),
                    'medicine_name': 'Amoxicillin 250mg',
                    'quantity': 1,
                    'price': 65.00,
                    'gst_rate': 12.0,
                    'gst_amount': 7.80,
                    'total': 72.80
                }
            ],
            'subtotal': 65.00,
            'total_gst': 7.80,
            'discount': 0.00,
            'total_amount': 72.80,
            'date': datetime.now().isoformat(),
            'created_by': str(admin_id)
        }
    ]
    db.sales.insert_many(sales_data)
    
    print("MongoDB demo data created successfully!")
    print(f"Created:")
    print(f"   - 1 Admin user")
    print(f"   - {len(suppliers_data)} Suppliers")
    print(f"   - {len(medicines_data)} Medicines")
    print(f"   - {len(purchases_data)} Purchase records")
    print(f"   - {len(sales_data)} Sales records")
    print(f"Total investment: Rs.{sum(p['total_cost'] for p in purchases_data)}")
    
except Exception as e:
    print(f"Error: {e}")
    print("Make sure MongoDB is running on localhost:27017")