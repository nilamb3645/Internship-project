from pymongo import MongoClient
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import random

# MongoDB connection
client = MongoClient('mongodb://localhost:27017/')
db = client['medical_store']

def create_admin_user():
    users_collection = db.users
    if not users_collection.find_one({'username': 'admin'}):
        admin_data = {
            'username': 'admin',
            'password': generate_password_hash('admin123'),
            'role': 'admin',
            'created_at': datetime.now()
        }
        users_collection.insert_one(admin_data)
        print("Admin user created")
    else:
        print("Admin user already exists")

def create_suppliers():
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
        }
    ]
    
    suppliers_collection.delete_many({})
    result = suppliers_collection.insert_many(suppliers_data)
    print(f"{len(result.inserted_ids)} suppliers created")
    return result.inserted_ids

def create_medicines(supplier_ids):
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
        }
    ]
    
    medicines_collection.delete_many({})
    result = medicines_collection.insert_many(medicines_data)
    print(f"{len(result.inserted_ids)} medicines created")
    return result.inserted_ids

def create_sample_sales():
    sales_collection = db.sales
    sales_collection.delete_many({})
    
    sale_data = {
        'customer_name': 'Rahul Gupta',
        'customer_phone': '9876543220',
        'items': [
            {
                'medicine_name': 'Paracetamol 500mg',
                'quantity': 2,
                'price': 2.50,
                'total': 5.00
            }
        ],
        'total_amount': 5.00,
        'date': datetime.now(),
        'created_by': 'admin'
    }
    
    sales_collection.insert_one(sale_data)
    print("Sample sale created")

def main():
    try:
        client.admin.command('ping')
        print("MongoDB connection successful")
        
        create_admin_user()
        supplier_ids = create_suppliers()
        medicine_ids = create_medicines(supplier_ids)
        create_sample_sales()
        
        print("\nDatabase setup completed!")
        print("MongoDB Compass Connection: mongodb://localhost:27017")
        print("Database: medical_store")
        print("Collections: users, suppliers, medicines, sales")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()