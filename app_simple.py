from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import json
import os
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'medical_store_secret_key_2024'

# File-based database
DATA_DIR = 'data'
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

def load_data(filename):
    filepath = os.path.join(DATA_DIR, f'{filename}.json')
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            return json.load(f)
    return []

def save_data(filename, data):
    filepath = os.path.join(DATA_DIR, f'{filename}.json')
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2, default=str)

def get_next_id(data):
    return max([item.get('id', 0) for item in data], default=0) + 1

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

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
        
        users = load_data('users')
        user = next((u for u in users if u['username'] == username), None)
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password!', 'error')
    
    return render_template('login_simple.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out!', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    medicines = load_data('medicines')
    sales = load_data('sales')
    
    total_medicines = len(medicines)
    low_stock = len([m for m in medicines if m['quantity'] < 10])
    expired_medicines = len([m for m in medicines if m['expiry_date'] < datetime.now().strftime('%Y-%m-%d')])
    
    today = datetime.now().strftime('%Y-%m-%d')
    today_sales = [s for s in sales if s['date'][:10] == today]
    today_revenue = sum(s['total_amount'] for s in today_sales)
    
    recent_sales = sorted(sales, key=lambda x: x['date'], reverse=True)[:5]
    
    return render_template('dashboard_simple.html', 
                         total_medicines=total_medicines,
                         low_stock=low_stock,
                         expired_medicines=expired_medicines,
                         today_revenue=today_revenue,
                         recent_sales=recent_sales,
                         now=datetime.now())

@app.route('/medicines')
@login_required
def medicines():
    medicines = load_data('medicines')
    return render_template('medicines.html', medicines=medicines)

@app.route('/add_medicine', methods=['GET', 'POST'])
@login_required
def add_medicine():
    if request.method == 'POST':
        medicines = load_data('medicines')
        
        medicine_data = {
            'id': get_next_id(medicines),
            'name': request.form['name'],
            'batch_number': request.form['batch_number'],
            'expiry_date': request.form['expiry_date'],
            'price': float(request.form['price']),
            'quantity': int(request.form['quantity']),
            'supplier_id': request.form['supplier_id'],
            'created_at': datetime.now().isoformat()
        }
        
        medicines.append(medicine_data)
        save_data('medicines', medicines)
        flash('Medicine added successfully!', 'success')
        return redirect(url_for('medicines'))
    
    suppliers = load_data('suppliers')
    return render_template('add_medicine.html', suppliers=suppliers)

@app.route('/sales')
@login_required
def sales():
    sales = load_data('sales')
    return render_template('sales.html', sales=sorted(sales, key=lambda x: x['date'], reverse=True))

@app.route('/new_sale', methods=['GET', 'POST'])
@login_required
def new_sale():
    if request.method == 'POST':
        medicines = load_data('medicines')
        sales = load_data('sales')
        
        items = []
        total_amount = 0
        
        medicine_ids = request.form.getlist('medicine_id')
        quantities = request.form.getlist('quantity')
        
        for i, medicine_id in enumerate(medicine_ids):
            if medicine_id and quantities[i]:
                medicine = next((m for m in medicines if m['id'] == int(medicine_id)), None)
                quantity = int(quantities[i])
                
                if medicine and medicine['quantity'] >= quantity:
                    item_total = medicine['price'] * quantity
                    items.append({
                        'medicine_id': medicine_id,
                        'medicine_name': medicine['name'],
                        'quantity': quantity,
                        'price': medicine['price'],
                        'total': item_total
                    })
                    total_amount += item_total
                    medicine['quantity'] -= quantity
        
        if items:
            sale_data = {
                'id': get_next_id(sales),
                'customer_name': request.form['customer_name'],
                'customer_phone': request.form.get('customer_phone', ''),
                'items': items,
                'total_amount': total_amount,
                'date': datetime.now().isoformat(),
                'created_by': session['user_id']
            }
            
            sales.append(sale_data)
            save_data('sales', sales)
            save_data('medicines', medicines)
            flash('Sale completed successfully!', 'success')
            return redirect(url_for('sales'))
    
    medicines = [m for m in load_data('medicines') if m['quantity'] > 0]
    return render_template('new_sale.html', medicines=medicines)

@app.route('/suppliers')
@login_required
def suppliers():
    suppliers = load_data('suppliers')
    return render_template('suppliers.html', suppliers=suppliers)

@app.route('/add_supplier', methods=['GET', 'POST'])
@login_required
def add_supplier():
    if request.method == 'POST':
        suppliers = load_data('suppliers')
        
        supplier_data = {
            'id': get_next_id(suppliers),
            'name': request.form['name'],
            'contact_person': request.form['contact_person'],
            'phone': request.form['phone'],
            'email': request.form['email'],
            'address': request.form['address'],
            'created_at': datetime.now().isoformat()
        }
        
        suppliers.append(supplier_data)
        save_data('suppliers', suppliers)
        flash('Supplier added successfully!', 'success')
        return redirect(url_for('suppliers'))
    
    return render_template('add_supplier.html')

@app.route('/reports')
@login_required
def reports():
    return render_template('reports.html')

@app.route('/stock_report')
@login_required
def stock_report():
    medicines = load_data('medicines')
    low_stock = [m for m in medicines if m['quantity'] < 10]
    expired = [m for m in medicines if m['expiry_date'] < datetime.now().strftime('%Y-%m-%d')]
    
    return render_template('stock_report.html', 
                         medicines=medicines,
                         low_stock=low_stock,
                         expired=expired)

@app.route('/sales_report')
@login_required
def sales_report():
    start_date = request.args.get('start_date', (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
    end_date = request.args.get('end_date', datetime.now().strftime('%Y-%m-%d'))
    
    sales = load_data('sales')
    filtered_sales = [s for s in sales if start_date <= s['date'][:10] <= end_date]
    total_sales = sum(sale['total_amount'] for sale in filtered_sales)
    
    return render_template('sales_report.html', 
                         sales=filtered_sales, 
                         total_sales=total_sales,
                         start_date=start_date,
                         end_date=end_date)

@app.route('/init_admin')
def init_admin():
    users = load_data('users')
    admin = next((u for u in users if u['username'] == 'admin'), None)
    
    if not admin:
        admin_data = {
            'id': get_next_id(users),
            'username': 'admin',
            'password': generate_password_hash('admin123'),
            'role': 'admin',
            'created_at': datetime.now().isoformat()
        }
        users.append(admin_data)
        save_data('users', users)
        return 'Admin user created successfully! Username: admin, Password: admin123'
    return 'Admin user already exists!'

if __name__ == '__main__':
    app.run(debug=True)