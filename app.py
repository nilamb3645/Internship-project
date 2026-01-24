from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_pymongo import PyMongo
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from bson.objectid import ObjectId
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'medical_store_secret_key_2024')
app.config['MONGO_URI'] = os.getenv('MONGO_URI', 'mongodb://localhost:27017/medical_store')

# Initialize MongoDB with error handling
try:
    mongo = PyMongo(app)
    # Test connection
    mongo.db.command('ping')
    print("MongoDB connected successfully!")
except Exception as e:
    print(f"MongoDB connection failed: {e}")
    print("Please ensure MongoDB is running on localhost:27017")
    # Don't exit, allow file-based fallback
    mongo = None

# Helper function to check if user is logged in
def login_required(f):
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

# Authentication Routes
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
        
        user = mongo.db.users.find_one({'username': username})
        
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
    if mongo is None:
        flash('Database connection unavailable', 'error')
        return render_template('dashboard.html', 
                             total_medicines=0,
                             low_stock=0,
                             expired_medicines=0,
                             recent_sales=[])
    
    try:
        # Get statistics
        total_medicines = mongo.db.medicines.count_documents({})
        low_stock = mongo.db.medicines.count_documents({'quantity': {'$lt': 10}})
        expired_medicines = mongo.db.medicines.count_documents({
            'expiry_date': {'$lt': datetime.now().strftime('%Y-%m-%d')}
        })
        
        # Recent sales
        recent_sales = list(mongo.db.sales.find().sort('date', -1).limit(5))
        
        return render_template('dashboard.html', 
                             total_medicines=total_medicines,
                             low_stock=low_stock,
                             expired_medicines=expired_medicines,
                             recent_sales=recent_sales)
    except Exception as e:
        flash(f'Database error: {str(e)}', 'error')
        return render_template('dashboard.html', 
                             total_medicines=0,
                             low_stock=0,
                             expired_medicines=0,
                             recent_sales=[])

# Medicine Management
@app.route('/medicines')
@login_required
def medicines():
    medicines = list(mongo.db.medicines.find())
    return render_template('medicines.html', medicines=medicines)

@app.route('/add_medicine', methods=['GET', 'POST'])
@login_required
def add_medicine():
    if request.method == 'POST':
        medicine_data = {
            'name': request.form['name'],
            'batch_number': request.form['batch_number'],
            'expiry_date': request.form['expiry_date'],
            'price': float(request.form['price']),
            'quantity': int(request.form['quantity']),
            'supplier_id': request.form['supplier_id'],
            'created_at': datetime.now()
        }
        
        mongo.db.medicines.insert_one(medicine_data)
        flash('Medicine added successfully!', 'success')
        return redirect(url_for('medicines'))
    
    suppliers = list(mongo.db.suppliers.find())
    return render_template('add_medicine.html', suppliers=suppliers)

@app.route('/edit_medicine/<medicine_id>', methods=['GET', 'POST'])
@login_required
def edit_medicine(medicine_id):
    medicine = mongo.db.medicines.find_one({'_id': ObjectId(medicine_id)})
    
    if request.method == 'POST':
        update_data = {
            'name': request.form['name'],
            'batch_number': request.form['batch_number'],
            'expiry_date': request.form['expiry_date'],
            'price': float(request.form['price']),
            'quantity': int(request.form['quantity']),
            'supplier_id': request.form['supplier_id'],
            'updated_at': datetime.now()
        }
        
        mongo.db.medicines.update_one(
            {'_id': ObjectId(medicine_id)},
            {'$set': update_data}
        )
        flash('Medicine updated successfully!', 'success')
        return redirect(url_for('medicines'))
    
    suppliers = list(mongo.db.suppliers.find())
    return render_template('edit_medicine.html', medicine=medicine, suppliers=suppliers)

@app.route('/delete_medicine/<medicine_id>')
@login_required
def delete_medicine(medicine_id):
    mongo.db.medicines.delete_one({'_id': ObjectId(medicine_id)})
    flash('Medicine deleted successfully!', 'success')
    return redirect(url_for('medicines'))

# Sales Management
@app.route('/sales')
@login_required
def sales():
    sales = list(mongo.db.sales.find().sort('date', -1))
    return render_template('sales.html', sales=sales)

@app.route('/new_sale', methods=['GET', 'POST'])
@login_required
def new_sale():
    if mongo is None:
        flash('Database connection unavailable', 'error')
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        try:
            items = []
            total_amount = 0
            
            medicine_ids = request.form.getlist('medicine_id')
            quantities = request.form.getlist('quantity')
            
            for i, medicine_id in enumerate(medicine_ids):
                if medicine_id and quantities[i]:
                    medicine = mongo.db.medicines.find_one({'_id': ObjectId(medicine_id)})
                    if not medicine:
                        flash(f'Medicine not found!', 'error')
                        continue
                        
                    quantity = int(quantities[i])
                    
                    # Check if enough stock
                    if medicine['quantity'] >= quantity:
                        # Check if not expired
                        if medicine['expiry_date'] >= datetime.now().strftime('%Y-%m-%d'):
                            item_total = medicine['price'] * quantity
                            items.append({
                                'medicine_id': medicine_id,
                                'medicine_name': medicine['name'],
                                'quantity': quantity,
                                'price': medicine['price'],
                                'total': item_total
                            })
                            total_amount += item_total
                            
                            # Update stock
                            mongo.db.medicines.update_one(
                                {'_id': ObjectId(medicine_id)},
                                {'$inc': {'quantity': -quantity}}
                            )
                        else:
                            flash(f'Medicine {medicine["name"]} is expired!', 'error')
                            return redirect(url_for('new_sale'))
                    else:
                        flash(f'Not enough stock for {medicine["name"]}!', 'error')
                        return redirect(url_for('new_sale'))
            
            if items:
                sale_data = {
                    'customer_name': request.form['customer_name'],
                    'customer_phone': request.form.get('customer_phone', ''),
                    'items': items,
                    'total_amount': total_amount,
                    'date': datetime.now(),
                    'created_by': session['user_id']
                }
                
                mongo.db.sales.insert_one(sale_data)
                flash('Sale completed successfully!', 'success')
                return redirect(url_for('sales'))
        except Exception as e:
            flash(f'Error processing sale: {str(e)}', 'error')
            return redirect(url_for('new_sale'))
    
    try:
        medicines = list(mongo.db.medicines.find({'quantity': {'$gt': 0}}))
        return render_template('new_sale.html', medicines=medicines)
    except Exception as e:
        flash(f'Error loading medicines: {str(e)}', 'error')
        return render_template('new_sale.html', medicines=[])

# Supplier Management
@app.route('/suppliers')
@login_required
def suppliers():
    suppliers = list(mongo.db.suppliers.find())
    return render_template('suppliers.html', suppliers=suppliers)

@app.route('/add_supplier', methods=['GET', 'POST'])
@login_required
def add_supplier():
    if request.method == 'POST':
        supplier_data = {
            'name': request.form['name'],
            'contact_person': request.form['contact_person'],
            'phone': request.form['phone'],
            'email': request.form['email'],
            'address': request.form['address'],
            'created_at': datetime.now()
        }
        
        mongo.db.suppliers.insert_one(supplier_data)
        flash('Supplier added successfully!', 'success')
        return redirect(url_for('suppliers'))
    
    return render_template('add_supplier.html')

@app.route('/edit_supplier/<supplier_id>', methods=['GET', 'POST'])
@login_required
def edit_supplier(supplier_id):
    supplier = mongo.db.suppliers.find_one({'_id': ObjectId(supplier_id)})
    
    if request.method == 'POST':
        update_data = {
            'name': request.form['name'],
            'contact_person': request.form['contact_person'],
            'phone': request.form['phone'],
            'email': request.form['email'],
            'address': request.form['address'],
            'updated_at': datetime.now()
        }
        
        mongo.db.suppliers.update_one(
            {'_id': ObjectId(supplier_id)},
            {'$set': update_data}
        )
        flash('Supplier updated successfully!', 'success')
        return redirect(url_for('suppliers'))
    
    return render_template('edit_supplier.html', supplier=supplier)

@app.route('/delete_supplier/<supplier_id>')
@login_required
def delete_supplier(supplier_id):
    mongo.db.suppliers.delete_one({'_id': ObjectId(supplier_id)})
    flash('Supplier deleted successfully!', 'success')
    return redirect(url_for('suppliers'))

# Reports
@app.route('/reports')
@login_required
def reports():
    return render_template('reports.html')

@app.route('/sales_report')
@login_required
def sales_report():
    # Get date range from query parameters
    start_date = request.args.get('start_date', (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
    end_date = request.args.get('end_date', datetime.now().strftime('%Y-%m-%d'))
    
    # Convert to datetime objects
    start_datetime = datetime.strptime(start_date, '%Y-%m-%d')
    end_datetime = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
    
    sales = list(mongo.db.sales.find({
        'date': {'$gte': start_datetime, '$lt': end_datetime}
    }).sort('date', -1))
    
    total_sales = sum(sale['total_amount'] for sale in sales)
    
    return render_template('sales_report.html', 
                         sales=sales, 
                         total_sales=total_sales,
                         start_date=start_date,
                         end_date=end_date)

@app.route('/stock_report')
@login_required
def stock_report():
    medicines = list(mongo.db.medicines.find())
    low_stock = [m for m in medicines if m['quantity'] < 10]
    expired = [m for m in medicines if m['expiry_date'] < datetime.now().strftime('%Y-%m-%d')]
    
    return render_template('stock_report.html', 
                         medicines=medicines,
                         low_stock=low_stock,
                         expired=expired)

# API endpoints for AJAX calls
@app.route('/api/medicine/<medicine_id>')
@login_required
def get_medicine(medicine_id):
    medicine = mongo.db.medicines.find_one({'_id': ObjectId(medicine_id)})
    if medicine:
        medicine['_id'] = str(medicine['_id'])
        return jsonify(medicine)
    return jsonify({'error': 'Medicine not found'}), 404

# Initialize admin user
@app.route('/init_admin')
def init_admin():
    # Check if admin already exists
    admin = mongo.db.users.find_one({'username': 'admin'})
    if not admin:
        admin_data = {
            'username': 'admin',
            'password': generate_password_hash('admin123'),
            'role': 'admin',
            'created_at': datetime.now()
        }
        mongo.db.users.insert_one(admin_data)
        return 'Admin user created successfully! Username: admin, Password: admin123'
    return 'Admin user already exists!'

if __name__ == '__main__':
    app.run(debug=True)