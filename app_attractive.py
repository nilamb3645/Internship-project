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

def role_required(allowed_roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            
            users = load_data('users')
            user = next((u for u in users if u['id'] == session['user_id']), None)
            
            if not user or user.get('role') not in allowed_roles:
                flash('Access denied. Insufficient permissions.', 'error')
                return redirect(url_for('dashboard'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def log_activity(action, details=''):
    activity_logs = load_data('activity_logs')
    log_entry = {
        'id': get_next_id(activity_logs),
        'user_id': session.get('user_id'),
        'username': session.get('username'),
        'action': action,
        'details': details,
        'timestamp': datetime.now().isoformat(),
        'ip_address': request.remote_addr
    }
    activity_logs.append(log_entry)
    save_data('activity_logs', activity_logs)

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
            session['role'] = user.get('role', 'staff')
            log_activity('LOGIN', f'User {username} logged in')
            flash('Welcome to MediCare Pro! Login successful.', 'success')
            return redirect(url_for('dashboard'))
        else:
            log_activity('LOGIN_FAILED', f'Failed login attempt for {username}')
            flash('Invalid credentials. Please check your username and password.', 'error')
    
    return render_template('login_attractive.html')

@app.route('/logout')
def logout():
    username = session.get('username', 'User')
    log_activity('LOGOUT', f'User {username} logged out')
    session.clear()
    flash(f'Goodbye {username}! You have been logged out successfully.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    medicines = load_data('medicines')
    sales = load_data('sales')
    purchases = load_data('purchases')
    
    total_medicines = len(medicines)
    low_stock = len([m for m in medicines if m['quantity'] < m.get('low_stock_threshold', 10)])
    expired_medicines = len([m for m in medicines if m['expiry_date'] < datetime.now().strftime('%Y-%m-%d')])
    
    today = datetime.now().strftime('%Y-%m-%d')
    today_sales = [s for s in sales if s['date'][:10] == today]
    today_revenue = sum(s['total_amount'] for s in today_sales)
    
    today_purchases = [p for p in purchases if p.get('date', '')[:10] == today]
    today_purchase_amount = sum(p.get('total_amount', 0) for p in today_purchases)
    
    recent_sales = sorted(sales, key=lambda x: x['date'], reverse=True)[:5]
    recent_purchases = sorted([p for p in purchases if p.get('date')], key=lambda x: x.get('date', ''), reverse=True)[:5]
    
    # Add supplier and medicine names to recent purchases for dashboard
    for purchase in recent_purchases:
        supplier = next((s for s in load_data('suppliers') if s['id'] == purchase.get('supplier_id')), None)
        purchase['supplier_name'] = supplier['name'] if supplier else f"Supplier #{purchase.get('supplier_id', 'N/A')}"
    
    # Ensure items is a list for each sale
    for sale in recent_sales:
        if not isinstance(sale.get('items'), list):
            sale['items'] = []
    
    return render_template('dashboard_simple_new.html', 
                         total_medicines=total_medicines,
                         low_stock=low_stock,
                         expired_medicines=expired_medicines,
                         today_revenue=today_revenue,
                         today_purchase_amount=today_purchase_amount,
                         recent_sales=recent_sales,
                         recent_purchases=recent_purchases,
                         now=datetime.now())

@app.route('/medicines')
@login_required
def medicines():
    medicines = load_data('medicines')
    return render_template('medicines.html', medicines=medicines)

@app.route('/add_medicine', methods=['GET', 'POST'])
@role_required(['admin', 'manager'])
def add_medicine():
    if request.method == 'POST':
        medicines = load_data('medicines')
        
        medicine_data = {
            'id': get_next_id(medicines),
            'name': request.form['name'],
            'brand': request.form.get('brand', ''),
            'category': request.form.get('category', 'General'),
            'batch_number': request.form['batch_number'],
            'expiry_date': request.form['expiry_date'],
            'price': float(request.form['price']),
            'quantity': int(request.form['quantity']),
            'low_stock_threshold': int(request.form.get('low_stock_threshold', 10)),
            'supplier_id': request.form['supplier_id'],
            'created_at': datetime.now().isoformat()
        }
        
        medicines.append(medicine_data)
        save_data('medicines', medicines)
        flash(f'Medicine "{medicine_data["name"]}" added successfully!', 'success')
        return redirect(url_for('medicines'))
    
    suppliers = load_data('suppliers')
    categories = ['Tablet', 'Syrup', 'Injection', 'Capsule', 'Ointment', 'Drops', 'General']
    return render_template('add_medicine.html', suppliers=suppliers, categories=categories)

@app.route('/edit_medicine/<int:medicine_id>', methods=['GET', 'POST'])
@role_required(['admin', 'manager'])
def edit_medicine(medicine_id):
    medicines = load_data('medicines')
    medicine = next((m for m in medicines if m['id'] == medicine_id), None)
    
    if not medicine:
        flash('Medicine not found!', 'error')
        return redirect(url_for('medicines'))
    
    if request.method == 'POST':
        medicine.update({
            'name': request.form['name'],
            'brand': request.form.get('brand', ''),
            'category': request.form.get('category', 'General'),
            'batch_number': request.form['batch_number'],
            'expiry_date': request.form['expiry_date'],
            'price': float(request.form['price']),
            'quantity': int(request.form['quantity']),
            'low_stock_threshold': int(request.form.get('low_stock_threshold', 10)),
            'supplier_id': request.form['supplier_id'],
            'updated_at': datetime.now().isoformat()
        })
        
        save_data('medicines', medicines)
        flash(f'Medicine "{medicine["name"]}" updated successfully!', 'success')
        return redirect(url_for('medicines'))
    
    suppliers = load_data('suppliers')
    return render_template('edit_medicine.html', medicine=medicine, suppliers=suppliers)

@app.route('/delete_medicine/<int:medicine_id>')
@role_required(['admin', 'manager'])
def delete_medicine(medicine_id):
    medicines = load_data('medicines')
    medicine = next((m for m in medicines if m['id'] == medicine_id), None)
    
    if medicine:
        medicines = [m for m in medicines if m['id'] != medicine_id]
        save_data('medicines', medicines)
        flash(f'Medicine "{medicine["name"]}" deleted successfully!', 'success')
    else:
        flash('Medicine not found!', 'error')
    
    return redirect(url_for('medicines'))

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
                        medicine['quantity'] -= quantity
                    else:
                        flash(f'Medicine {medicine["name"]} is expired!', 'error')
                        return redirect(url_for('new_sale'))
                else:
                    flash(f'Not enough stock for {medicine["name"] if medicine else "selected medicine"}!', 'error')
                    return redirect(url_for('new_sale'))
        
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
            flash(f'Sale completed successfully! Total: ₹{total_amount:.2f}', 'success')
            return redirect(url_for('sales'))
        else:
            flash('No valid items selected for sale!', 'error')
    
    medicines = [m for m in load_data('medicines') if m['quantity'] > 0 and m['expiry_date'] >= datetime.now().strftime('%Y-%m-%d')]
    return render_template('new_sale.html', medicines=medicines)

@app.route('/suppliers')
@role_required(['admin', 'manager'])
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
        flash(f'Supplier "{supplier_data["name"]}" added successfully!', 'success')
        return redirect(url_for('suppliers'))
    
    return render_template('add_supplier.html')

@app.route('/edit_supplier/<int:supplier_id>', methods=['GET', 'POST'])
@login_required
def edit_supplier(supplier_id):
    suppliers = load_data('suppliers')
    supplier = next((s for s in suppliers if s['id'] == supplier_id), None)
    
    if not supplier:
        flash('Supplier not found!', 'error')
        return redirect(url_for('suppliers'))
    
    if request.method == 'POST':
        supplier.update({
            'name': request.form['name'],
            'contact_person': request.form['contact_person'],
            'phone': request.form['phone'],
            'email': request.form['email'],
            'address': request.form['address'],
            'updated_at': datetime.now().isoformat()
        })
        
        save_data('suppliers', suppliers)
        flash(f'Supplier "{supplier["name"]}" updated successfully!', 'success')
        return redirect(url_for('suppliers'))
    
    return render_template('edit_supplier.html', supplier=supplier)

@app.route('/delete_supplier/<int:supplier_id>')
@login_required
def delete_supplier(supplier_id):
    suppliers = load_data('suppliers')
    supplier = next((s for s in suppliers if s['id'] == supplier_id), None)
    
    if supplier:
        suppliers = [s for s in suppliers if s['id'] != supplier_id]
        save_data('suppliers', suppliers)
        flash(f'Supplier "{supplier["name"]}" deleted successfully!', 'success')
    else:
        flash('Supplier not found!', 'error')
    
    return redirect(url_for('suppliers'))

@app.route('/purchases')
@role_required(['admin', 'manager'])
def purchases():
    purchases = load_data('purchases')
    suppliers = load_data('suppliers')
    medicines = load_data('medicines')
    
    # Add supplier and medicine names to purchases
    for purchase in purchases:
        supplier = next((s for s in suppliers if s['id'] == purchase.get('supplier_id')), None)
        medicine = next((m for m in medicines if m['id'] == purchase.get('medicine_id')), None)
        purchase['supplier_name'] = supplier['name'] if supplier else f"Supplier #{purchase.get('supplier_id', 'N/A')}"
        purchase['medicine_name'] = medicine['name'] if medicine else f"Medicine #{purchase.get('medicine_id', 'N/A')}"
    
    return render_template('purchases.html', purchases=sorted(purchases, key=lambda x: x.get('date', ''), reverse=True))

@app.route('/add_purchase', methods=['GET', 'POST'])
@login_required
def add_purchase():
    if request.method == 'POST':
        purchases = load_data('purchases')
        medicines = load_data('medicines')
        
        purchase_data = {
            'id': get_next_id(purchases),
            'supplier_id': request.form['supplier_id'],
            'medicine_id': request.form['medicine_id'],
            'quantity': int(request.form['quantity']),
            'purchase_price': float(request.form['purchase_price']),
            'total_amount': int(request.form['quantity']) * float(request.form['purchase_price']),
            'date': datetime.now().isoformat(),
            'created_by': session['user_id']
        }
        
        # Update medicine stock
        medicine = next((m for m in medicines if m['id'] == int(request.form['medicine_id'])), None)
        if medicine:
            medicine['quantity'] += int(request.form['quantity'])
            save_data('medicines', medicines)
        
        purchases.append(purchase_data)
        save_data('purchases', purchases)
        flash(f'Purchase added successfully! Total: ₹{purchase_data["total_amount"]:.2f}', 'success')
        return redirect(url_for('purchases'))
    
    suppliers = load_data('suppliers')
    medicines = load_data('medicines')
    return render_template('add_purchase.html', suppliers=suppliers, medicines=medicines)

@app.route('/reports')
@role_required(['admin', 'manager'])
def reports():
    return render_template('reports_simple_new.html')

@app.route('/stock_report')
@login_required
def stock_report():
    medicines = load_data('medicines')
    low_stock = [m for m in medicines if m['quantity'] < m.get('low_stock_threshold', 10)]
    expired = [m for m in medicines if m['expiry_date'] < datetime.now().strftime('%Y-%m-%d')]
    
    total_value = sum(m['price'] * m['quantity'] for m in medicines)
    
    return render_template('stock_report.html', 
                         medicines=medicines,
                         low_stock=low_stock,
                         expired=expired,
                         total_value=total_value)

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

@app.route('/users')
@role_required(['admin', 'manager'])
def users():
    users = load_data('users')
    return render_template('users.html', users=users)

@app.route('/add_user', methods=['GET', 'POST'])
@role_required(['admin', 'manager'])
def add_user():
    if request.method == 'POST':
        users = load_data('users')
        
        # Check if username already exists
        if any(u['username'] == request.form['username'] for u in users):
            flash('Username already exists!', 'error')
            return render_template('add_user.html')
        
        user_data = {
            'id': get_next_id(users),
            'username': request.form['username'],
            'password': generate_password_hash(request.form['password']),
            'role': request.form['role'],
            'full_name': request.form['full_name'],
            'email': request.form.get('email', ''),
            'phone': request.form.get('phone', ''),
            'status': 'active',
            'created_at': datetime.now().isoformat(),
            'created_by': session['user_id']
        }
        
        users.append(user_data)
        save_data('users', users)
        log_activity('USER_CREATED', f'Created user: {user_data["username"]} with role: {user_data["role"]}')
        flash(f'User "{user_data["username"]}" created successfully!', 'success')
        return redirect(url_for('users'))
    
    return render_template('add_user.html')

@app.route('/edit_user/<int:user_id>', methods=['GET', 'POST'])
@role_required(['admin', 'manager'])
def edit_user(user_id):
    users = load_data('users')
    user = next((u for u in users if u['id'] == user_id), None)
    
    if not user:
        flash('User not found!', 'error')
        return redirect(url_for('users'))
    
    if request.method == 'POST':
        user.update({
            'full_name': request.form['full_name'],
            'email': request.form.get('email', ''),
            'phone': request.form.get('phone', ''),
            'role': request.form['role'],
            'status': request.form['status'],
            'updated_at': datetime.now().isoformat(),
            'updated_by': session['user_id']
        })
        
        # Update password if provided
        if request.form.get('password'):
            user['password'] = generate_password_hash(request.form['password'])
        
        save_data('users', users)
        log_activity('USER_UPDATED', f'Updated user: {user["username"]}')
        flash(f'User "{user["username"]}" updated successfully!', 'success')
        return redirect(url_for('users'))
    
    return render_template('edit_user.html', user=user)

@app.route('/activity_logs')
@role_required(['admin', 'manager'])
def activity_logs():
    logs = load_data('activity_logs')
    return render_template('activity_logs.html', logs=sorted(logs, key=lambda x: x.get('timestamp', ''), reverse=True)[:100])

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
            'full_name': 'System Administrator',
            'email': 'admin@medstore.com',
            'phone': '',
            'status': 'active',
            'created_at': datetime.now().isoformat()
        }
        users.append(admin_data)
        save_data('users', users)
        return 'Admin user created successfully! Username: admin, Password: admin123, Role: admin'
    return 'Admin user already exists!'

@app.route('/generate_receipt/<int:sale_id>')
@login_required
def generate_receipt(sale_id):
    sales = load_data('sales')
    sale = next((s for s in sales if s['id'] == sale_id), None)
    
    if not sale:
        flash('Sale not found!', 'error')
        return redirect(url_for('sales'))
    
    medicines = load_data('medicines')
    # Add medicine details to sale items
    for item in sale.get('items', []):
        medicine = next((m for m in medicines if m['id'] == int(item.get('medicine_id', 0))), None)
        if medicine:
            item['medicine_details'] = medicine
    
    return render_template('receipt.html', sale=sale, current_datetime=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

@app.route('/generate_purchase_order', methods=['GET', 'POST'])
@role_required(['admin', 'manager'])
def generate_purchase_order():
    if request.method == 'POST':
        suppliers = load_data('suppliers')
        medicines = load_data('medicines')
        
        supplier_id = int(request.form['supplier_id'])
        supplier = next((s for s in suppliers if s['id'] == supplier_id), None)
        
        selected_medicines = request.form.getlist('medicine_ids')
        quantities = request.form.getlist('quantities')
        
        po_items = []
        for i, med_id in enumerate(selected_medicines):
            if med_id and quantities[i]:
                medicine = next((m for m in medicines if m['id'] == int(med_id)), None)
                if medicine:
                    po_items.append({
                        'medicine': medicine,
                        'quantity': int(quantities[i])
                    })
        
        po_data = {
            'po_number': f'PO-{datetime.now().strftime("%Y%m%d%H%M%S")}',
            'supplier': supplier,
            'items': po_items,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'created_by': session['username']
        }
        
        return render_template('purchase_order.html', po=po_data)
    
    suppliers = load_data('suppliers')
    medicines = load_data('medicines')
    return render_template('create_purchase_order.html', suppliers=suppliers, medicines=medicines)

@app.route('/stock_report_detailed')
@role_required(['admin', 'manager'])
def stock_report_detailed():
    medicines = load_data('medicines')
    suppliers = load_data('suppliers')
    
    # Add supplier details to medicines
    for medicine in medicines:
        supplier = next((s for s in suppliers if s['id'] == medicine.get('supplier_id')), None)
        medicine['supplier_name'] = supplier['name'] if supplier else 'Unknown'
    
    low_stock = [m for m in medicines if m['quantity'] < m.get('low_stock_threshold', 10)]
    expired = [m for m in medicines if m['expiry_date'] < datetime.now().strftime('%Y-%m-%d')]
    expiring_soon = [m for m in medicines if datetime.now().strftime('%Y-%m-%d') <= m['expiry_date'] <= (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')]
    
    total_value = sum(m['price'] * m['quantity'] for m in medicines)
    
    return render_template('stock_report_detailed.html', 
                         medicines=medicines,
                         low_stock=low_stock,
                         expired=expired,
                         expiring_soon=expiring_soon,
                         total_value=total_value,
                         current_date=datetime.now().strftime('%Y-%m-%d'))

@app.route('/tax_report')
@role_required(['admin', 'manager'])
def tax_report():
    start_date = request.args.get('start_date', (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
    end_date = request.args.get('end_date', datetime.now().strftime('%Y-%m-%d'))
    
    sales = load_data('sales')
    medicines = load_data('medicines')
    
    filtered_sales = [s for s in sales if start_date <= s['date'][:10] <= end_date]
    
    tax_data = {'5': 0, '12': 0, '18': 0}
    total_sales = 0
    
    for sale in filtered_sales:
        for item in sale.get('items', []):
            medicine = next((m for m in medicines if m['id'] == int(item.get('medicine_id', 0))), None)
            if medicine:
                gst_rate = str(int(float(medicine.get('gst_rate', 12))))
                item_total = item.get('total', 0)
                tax_amount = (item_total * float(gst_rate)) / (100 + float(gst_rate))
                if gst_rate in tax_data:
                    tax_data[gst_rate] += tax_amount
                total_sales += item_total
    
    total_tax = sum(tax_data.values())
    
    return render_template('tax_report.html', 
                         tax_data=tax_data,
                         total_sales=total_sales,
                         total_tax=total_tax,
                         start_date=start_date,
                         end_date=end_date,
                         filtered_sales=filtered_sales,
                         current_datetime=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

if __name__ == '__main__':
    app.run(debug=True, port=5001)