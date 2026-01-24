#!/usr/bin/env python3
"""
MongoDB Setup Script for Medical Store Management System
This script creates sample data that will be visible in MongoDB Compass
"""

from pymongo import MongoClient
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import random

# MongoDB connection
client = MongoClient('mongodb://localhost:27017/')
db = client['medical_store']

def create_admin_user():
    """Create admin user"""
    users_collection = db.users
    
    # Check if admin exists
    if not users_collection.find_one({'username': 'admin'}):
        admin_data = {
            'username': 'admin',
            'password': generate_password_hash('admin123'),
            'role': 'admin',
            'created_at': datetime.now()
        }
        users_collection.insert_one(admin_data)
        print("✓ Admin user created")
    else:
        print("✓ Admin user already exists")

def create_suppliers():
    """Create sample suppliers"""
    suppliers_collection = db.suppliers
    
    suppliers_data = [
        {
            'name': 'MediCorp Pharmaceuticals',
            'contact_person': 'Rajesh Kumar',
            'phone': '9876543210',
            'email': 'rajesh@medicorp.com',
            'address': 'Sector 18, Noida, UP',
            'created_at': datetime.now()
        },
        {
            'name': 'HealthPlus Distributors',
            'contact_person': 'Priya Sharma',
            'phone': '9876543211',
            'email': 'priya@healthplus.com',
            'address': 'Connaught Place, New Delhi',
            'created_at': datetime.now()
        },
        {
            'name': 'Wellness Medical Supply',
            'contact_person': 'Amit Singh',
            'phone': '9876543212',
            'email': 'amit@wellness.com',
            'address': 'MG Road, Gurgaon, HR',
            'created_at': datetime.now()
        }
    ]
    
    # Clear existing suppliers
    suppliers_collection.delete_many({})
    
    # Insert new suppliers
    result = suppliers_collection.insert_many(suppliers_data)
    print(f"✓ {len(result.inserted_ids)} suppliers created")
    return result.inserted_ids

def create_medicines(supplier_ids):
    """Create sample medicines"""
    medicines_collection = db.medicines
    
    medicines_data = [
        {
            'name': 'Paracetamol 500mg',
            'batch_number': 'PCM001',
            'expiry_date': '2025-12-31',
            'price': 2.50,
            'quantity': 100,
            'supplier_id': str(supplier_ids[0]),
            'created_at': datetime.now()
        },
        {
            'name': 'Amoxicillin 250mg',
            'batch_number': 'AMX002',
            'expiry_date': '2025-06-30',
            'price': 15.00,
            'quantity': 50,
            'supplier_id': str(supplier_ids[1]),
            'created_at': datetime.now()
        },
        {
            'name': 'Ibuprofen 400mg',
            'batch_number': 'IBU003',
            'expiry_date': '2025-09-15',
            'price': 8.75,
            'quantity': 75,
            'supplier_id': str(supplier_ids[0]),
            'created_at': datetime.now()
        },
        {
            'name': 'Cough Syrup',
            'batch_number': 'CS004',
            'expiry_date': '2024-12-31',
            'price': 45.00,
            'quantity': 25,
            'supplier_id': str(supplier_ids[2]),
            'created_at': datetime.now()
        },
        {
            'name': 'Vitamin D3 Tablets',
            'batch_number': 'VD005',
            'expiry_date': '2026-03-20',
            'price': 120.00,
            'quantity': 5,  # Low stock for testing
            'supplier_id': str(supplier_ids[1]),
            'created_at': datetime.now()
        }
    ]
    
    # Clear existing medicines
    medicines_collection.delete_many({})
    
    # Insert new medicines
    result = medicines_collection.insert_many(medicines_data)
    print(f"✓ {len(result.inserted_ids)} medicines created")
    return result.inserted_ids

def create_sample_sales(medicine_ids):
    """Create sample sales data"""
    sales_collection = db.sales
    
    # Clear existing sales
    sales_collection.delete_many({})
    
    # Create sample sales
    for i in range(5):
        sale_date = datetime.now() - timedelta(days=random.randint(1, 30))
        
        # Random customer data
        customers = [
            {'name': 'Rahul Gupta', 'phone': '9876543220'},
            {'name': 'Sunita Devi', 'phone': '9876543221'},
            {'name': 'Vikash Kumar', 'phone': '9876543222'},
            {'name': 'Anita Sharma', 'phone': '9876543223'},
            {'name': 'Manoj Singh', 'phone': '9876543224'}
        ]
        
        customer = random.choice(customers)
        
        # Random items (1-3 items per sale)
        num_items = random.randint(1, 3)
        selected_medicines = random.sample(medicine_ids, num_items)
        
        items = []
        total_amount = 0
        
        for med_id in selected_medicines:
            # Get medicine details (simulate)
            medicine_names = ['Paracetamol 500mg', 'Amoxicillin 250mg', 'Ibuprofen 400mg', 'Cough Syrup', 'Vitamin D3 Tablets']
            medicine_prices = [2.50, 15.00, 8.75, 45.00, 120.00]
            
            idx = medicine_ids.index(med_id)
            quantity = random.randint(1, 5)
            price = medicine_prices[idx % len(medicine_prices)]
            item_total = price * quantity
            
            items.append({
                'medicine_id': str(med_id),
                'medicine_name': medicine_names[idx % len(medicine_names)],
                'quantity': quantity,
                'price': price,
                'total': item_total
            })
            
            total_amount += item_total
        
        sale_data = {
            'customer_name': customer['name'],
            'customer_phone': customer['phone'],
            'items': items,
            'total_amount': total_amount,
            'date': sale_date,
            'created_by': 'admin'
        }
        
        sales_collection.insert_one(sale_data)
    
    print("✓ 5 sample sales created")

def main():
    print("Setting up Medical Store Management System Database...")
    print("=" * 60)
    
    try:
        # Test connection
        client.admin.command('ping')
        print("✓ MongoDB connection successful")
        
        # Create collections and data
        create_admin_user()
        supplier_ids = create_suppliers()
        medicine_ids = create_medicines(supplier_ids)
        create_sample_sales(medicine_ids)
        
        print("\n" + "=" * 60)
        print("Database setup completed successfully!")
        print("\nMongoDB Compass Connection Details:")
        print("- Host: localhost")
        print("- Port: 27017")
        print("- Database: medical_store")
        print("\nCollections created:")
        print("- users (Admin login data)")
        print("- suppliers (Supplier information)")
        print("- medicines (Medicine inventory)")
        print("- sales (Sales transactions)")
        print("\nLogin Credentials:")
        print("- Username: admin")
        print("- Password: admin123")
        
    except Exception as e:
        print(f"Error: {e}")
        print("\nPlease ensure MongoDB is running on localhost:27017")

if __name__ == "__main__":
    main()