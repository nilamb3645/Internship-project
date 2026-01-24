from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, make_response
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from functools import wraps
from bson.objectid import ObjectId
import os

try:
    from pymongo import MongoClient
    from pymongo.errors import ConnectionFailure
    MONGODB_AVAILABLE = True
except ImportError:
    MONGODB_AVAILABLE = False

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from io import BytesIO
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

app = Flask(__name__)
app.config['SECRET_KEY'] = 'medical_store_secret_key_2024'

# MongoDB Configuration
MONGO_URI = "mongodb://localhost:27017/"
DATABASE_NAME = "medical_store"

# Initialize MongoDB connection
if MONGODB_AVAILABLE:
    try:
        client = MongoClient(MONGO_URI)
        db = client[DATABASE_NAME]
        # Test connection
        client.admin.command('ping')
        print("MongoDB connected successfully!")
    except ConnectionFailure:
        print("❌ MongoDB connection failed!")
        db = None
else:
    print("❌ PyMongo not installed!")
    db = None

# Helper function to check if user is logged in
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Helper function to convert ObjectId to string
def serialize_doc(doc):
    if doc:
        doc['_id'] = str(doc['_id'])
        return doc
    return None

def serialize_docs(docs):
    return [serialize_doc(doc) for doc in docs]

# Authentication Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if db is None:
        flash('Database connection error!', 'error')
        return render_template('login.html')
        
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = db.users.find_one({'username': username})
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = str(user['_id'])
            session['username'] = user['username']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password!', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out!', 'info')
    return redirect(url_for('login'))

# Dashboard
@app.route('/dashboard')
@login_required
def dashboard():
    if db is None:
        flash('Database connection error!', 'error')
        return render_template('dashboard.html')
        
    total_medicines = db.medicines.count_documents({})
    low_stock = db.medicines.count_documents({'quantity': {'$lt': 10}})
    expired_medicines = db.medicines.count_documents({'expiry_date': {'$lt': datetime.now().strftime('%Y-%m-%d')}})
    
    # Today's sales
    today = datetime.now().strftime('%Y-%m-%d')
    today_sales = list(db.sales.find({'date': {'$regex': f'^{today}'}}))
    today_revenue = sum(sale['total_amount'] for sale in today_sales)
    
    recent_sales = list(db.sales.find().sort('date', -1).limit(5))
    recent_sales = serialize_docs(recent_sales)
    
    return render_template('dashboard.html', 
                         total_medicines=total_medicines,
                         low_stock=low_stock,
                         expired_medicines=expired_medicines,
                         near_expiry=0,
                         today_revenue=today_revenue,
                         recent_sales=recent_sales,
                         now=datetime.now())

# Medicine Management
@app.route('/medicines')
@login_required
def medicines():
    if db is None:
        flash('Database connection error!', 'error')
        return render_template('medicines.html', medicines=[], categories=[])
        
    medicines = list(db.medicines.find())
    medicines = serialize_docs(medicines)
    categories = db.medicines.distinct('category')
    return render_template('medicines.html', medicines=medicines, categories=categories)

@app.route('/add_medicine', methods=['GET', 'POST'])
@login_required
def add_medicine():
    if db is None:
        flash('Database connection error!', 'error')
        return redirect(url_for('medicines'))
        
    if request.method == 'POST':
        medicine_data = {
            'name': request.form['name'],
            'brand': request.form.get('brand', ''),
            'category': request.form.get('category', 'General'),
            'manufacturer': request.form.get('manufacturer', ''),
            'batch_number': request.form['batch_number'],
            'expiry_date': request.form['expiry_date'],
            'price': float(request.form['price']),
            'purchase_price': float(request.form.get('purchase_price') or 0),
            'mrp': float(request.form.get('mrp') or request.form['price']),
            'quantity': int(request.form['quantity']),
            'low_stock_threshold': int(request.form.get('low_stock_threshold', 10)),
            'supplier_id': request.form['supplier_id'],
            'gst_rate': float(request.form.get('gst_rate') or 18),
            'created_at': datetime.now()
        }
        
        db.medicines.insert_one(medicine_data)
        flash('Medicine added successfully!', 'success')
        return redirect(url_for('medicines'))
    
    suppliers = list(db.suppliers.find())
    suppliers = serialize_docs(suppliers)
    categories = ['Tablet', 'Syrup', 'Injection', 'Capsule', 'Ointment', 'Drops', 'Powder', 'Other']
    return render_template('add_medicine.html', suppliers=suppliers, categories=categories)

@app.route('/edit_medicine/<medicine_id>', methods=['GET', 'POST'])
@login_required
def edit_medicine(medicine_id):
    if not db:
        flash('Database connection error!', 'error')
        return redirect(url_for('medicines'))
        
    medicine = db.medicines.find_one({'_id': ObjectId(medicine_id)})
    medicine = serialize_doc(medicine)
    
    if request.method == 'POST':
        update_data = {
            'name': request.form['name'],
            'brand': request.form.get('brand', ''),
            'category': request.form.get('category', 'General'),
            'manufacturer': request.form.get('manufacturer', ''),
            'batch_number': request.form['batch_number'],
            'expiry_date': request.form['expiry_date'],
            'price': float(request.form['price']),
            'purchase_price': float(request.form.get('purchase_price') or 0),
            'mrp': float(request.form.get('mrp') or request.form['price']),
            'quantity': int(request.form['quantity']),
            'low_stock_threshold': int(request.form.get('low_stock_threshold', 10)),
            'supplier_id': request.form['supplier_id'],
            'gst_rate': float(request.form.get('gst_rate') or 18),
            'updated_at': datetime.now()
        }
        
        db.medicines.update_one({'_id': ObjectId(medicine_id)}, {'$set': update_data})
        flash('Medicine updated successfully!', 'success')
        return redirect(url_for('medicines'))
    
    suppliers = list(db.suppliers.find())
    suppliers = serialize_docs(suppliers)
    categories = ['Tablet', 'Syrup', 'Injection', 'Capsule', 'Ointment', 'Drops', 'Powder', 'Other']
    return render_template('edit_medicine.html', medicine=medicine, suppliers=suppliers, categories=categories)

@app.route('/delete_medicine/<medicine_id>')
@login_required
def delete_medicine(medicine_id):
    if not db:
        flash('Database connection error!', 'error')
        return redirect(url_for('medicines'))
        
    db.medicines.delete_one({'_id': ObjectId(medicine_id)})
    flash('Medicine deleted successfully!', 'success')
    return redirect(url_for('medicines'))

# Sales Management
@app.route('/sales')
@login_required
def sales():
    if not db:
        flash('Database connection error!', 'error')
        return render_template('sales.html', sales=[])
        
    sales = list(db.sales.find().sort('date', -1))
    sales = serialize_docs(sales)
    return render_template('sales.html', sales=sales)

# Supplier Management
@app.route('/suppliers')
@login_required
def suppliers():
    if not db:
        flash('Database connection error!', 'error')
        return render_template('suppliers.html', suppliers=[])
        
    suppliers = list(db.suppliers.find())
    suppliers = serialize_docs(suppliers)
    return render_template('suppliers.html', suppliers=suppliers)

@app.route('/add_supplier', methods=['GET', 'POST'])
@login_required
def add_supplier():
    if not db:
        flash('Database connection error!', 'error')
        return redirect(url_for('suppliers'))
        
    if request.method == 'POST':
        supplier_data = {
            'name': request.form['name'],
            'contact_person': request.form['contact_person'],
            'phone': request.form['phone'],
            'email': request.form['email'],
            'address': request.form['address'],
            'created_at': datetime.now()
        }
        
        db.suppliers.insert_one(supplier_data)
        flash('Supplier added successfully!', 'success')
        return redirect(url_for('suppliers'))
    
    return render_template('add_supplier.html')

# Purchase Management
@app.route('/purchases')
@login_required
def purchases():
    if not db:
        flash('Database connection error!', 'error')
        return render_template('purchases.html', purchases=[], suppliers=[])
        
    purchases = list(db.purchases.find().sort('date', -1))
    purchases = serialize_docs(purchases)
    
    # Add medicine names
    for purchase in purchases:
        medicine = db.medicines.find_one({'_id': ObjectId(purchase['medicine_id'])})
        if medicine:
            purchase['medicine_name'] = medicine['name']
    
    suppliers = list(db.suppliers.find())
    suppliers = serialize_docs(suppliers)
    return render_template('purchases.html', purchases=purchases, suppliers=suppliers)

@app.route('/add_purchase', methods=['GET', 'POST'])
@login_required
def add_purchase():
    if not db:
        flash('Database connection error!', 'error')
        return redirect(url_for('purchases'))
        
    if request.method == 'POST':
        purchase_data = {
            'supplier_id': request.form['supplier_id'],
            'medicine_id': request.form['medicine_id'],
            'quantity': int(request.form['quantity']),
            'purchase_price': float(request.form['purchase_price']),
            'total_cost': float(request.form['purchase_price']) * int(request.form['quantity']),
            'date': request.form['date'],
            'invoice_number': request.form.get('invoice_number', ''),
            'created_at': datetime.now(),
            'created_by': session['user_id']
        }
        
        # Update medicine stock
        db.medicines.update_one(
            {'_id': ObjectId(request.form['medicine_id'])},
            {
                '$inc': {'quantity': int(request.form['quantity'])},
                '$set': {'purchase_price': float(request.form['purchase_price'])}
            }
        )
        
        db.purchases.insert_one(purchase_data)
        flash('Purchase added successfully!', 'success')
        return redirect(url_for('purchases'))
    
    suppliers = list(db.suppliers.find())
    suppliers = serialize_docs(suppliers)
    medicines = list(db.medicines.find())
    medicines = serialize_docs(medicines)
    return render_template('add_purchase.html', suppliers=suppliers, medicines=medicines)

# Reports
@app.route('/reports')
@login_required
def reports():
    return render_template('reports.html')

# Initialize admin user
@app.route('/init_admin')
def init_admin():
    if db is None:
        return 'Database connection error!'
        
    admin = db.users.find_one({'username': 'admin'})
    
    if not admin:
        admin_data = {
            'username': 'admin',
            'password': generate_password_hash('admin123'),
            'role': 'admin',
            'created_at': datetime.now()
        }
        db.users.insert_one(admin_data)
        return 'Admin user created successfully! Username: admin, Password: admin123'
    return 'Admin user already exists!'

if __name__ == '__main__':
    if not MONGODB_AVAILABLE:
        print("Please install PyMongo: pip install pymongo")
    elif db is None:
        print("Please start MongoDB service")
    else:
        print("Starting Medical Store Management System with MongoDB...")
    
    app.run(debug=True)