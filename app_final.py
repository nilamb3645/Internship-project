from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from functools import wraps
from bson.objectid import ObjectId
import pymongo

app = Flask(__name__)
app.config['SECRET_KEY'] = 'medical_store_secret_key_2024'

# MongoDB connection
try:
    client = pymongo.MongoClient("mongodb://localhost:27017/")
    db = client["medical_store"]
    client.admin.command('ping')
    print("MongoDB connected successfully!")
except Exception as e:
    print(f"MongoDB connection failed: {e}")
    db = None

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def serialize_doc(doc):
    if doc and '_id' in doc:
        doc['_id'] = str(doc['_id'])
    return doc

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if db is not None:
            user = db.users.find_one({'username': username})
            if user and check_password_hash(user['password'], password):
                session['user_id'] = str(user['_id'])
                session['username'] = user['username']
                flash('Login successful!', 'success')
                return redirect(url_for('dashboard'))
        
        flash('Invalid credentials!', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    if db is None:
        flash('Database error!', 'error')
        return render_template('dashboard.html', total_medicines=0, low_stock=0, expired_medicines=0, near_expiry=0, today_revenue=0, recent_sales=[])
    
    total_medicines = db.medicines.count_documents({})
    low_stock = db.medicines.count_documents({'quantity': {'$lt': 10}})
    expired_medicines = db.medicines.count_documents({'expiry_date': {'$lt': datetime.now().strftime('%Y-%m-%d')}})
    
    today = datetime.now().strftime('%Y-%m-%d')
    today_sales = list(db.sales.find({'date': {'$regex': f'^{today}'}}))
    today_revenue = sum(sale.get('total_amount', 0) for sale in today_sales)
    
    recent_sales = list(db.sales.find().sort('date', -1).limit(5))
    for sale in recent_sales:
        serialize_doc(sale)
    
    return render_template('dashboard.html', 
                         total_medicines=total_medicines,
                         low_stock=low_stock,
                         expired_medicines=expired_medicines,
                         near_expiry=0,
                         today_revenue=today_revenue,
                         recent_sales=recent_sales,
                         now=datetime.now())

@app.route('/medicines')
@login_required
def medicines():
    if db is None:
        return render_template('medicines.html', medicines=[], categories=[])
    
    medicines = list(db.medicines.find())
    for medicine in medicines:
        serialize_doc(medicine)
    
    categories = db.medicines.distinct('category')
    return render_template('medicines.html', medicines=medicines, categories=categories)

@app.route('/add_medicine', methods=['GET', 'POST'])
@login_required
def add_medicine():
    if request.method == 'POST' and db is not None:
        medicine_data = {
            'name': request.form['name'],
            'brand': request.form.get('brand', ''),
            'category': request.form.get('category', 'General'),
            'batch_number': request.form['batch_number'],
            'expiry_date': request.form['expiry_date'],
            'price': float(request.form['price']),
            'purchase_price': float(request.form.get('purchase_price') or 0),
            'quantity': int(request.form['quantity']),
            'supplier_id': request.form['supplier_id'],
            'created_at': datetime.now()
        }
        
        db.medicines.insert_one(medicine_data)
        flash('Medicine added successfully!', 'success')
        return redirect(url_for('medicines'))
    
    suppliers = list(db.suppliers.find()) if db is not None else []
    for supplier in suppliers:
        serialize_doc(supplier)
    
    categories = ['Tablet', 'Syrup', 'Injection', 'Capsule', 'Other']
    return render_template('add_medicine.html', suppliers=suppliers, categories=categories)

@app.route('/suppliers')
@login_required
def suppliers():
    if db is None:
        return render_template('suppliers.html', suppliers=[])
    
    suppliers = list(db.suppliers.find())
    for supplier in suppliers:
        serialize_doc(supplier)
    
    return render_template('suppliers.html', suppliers=suppliers)

@app.route('/sales')
@login_required
def sales():
    if db is None:
        return render_template('sales.html', sales=[])
    
    sales = list(db.sales.find().sort('date', -1))
    for sale in sales:
        serialize_doc(sale)
    
    return render_template('sales.html', sales=sales)

@app.route('/reports')
@login_required
def reports():
    return render_template('reports.html')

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
        return 'Admin user created! Username: admin, Password: admin123'
    return 'Admin user already exists!'

if __name__ == '__main__':
    print("Starting Medical Store Management System...")
    app.run(debug=False, port=5000)