from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, make_response
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import json
import os
from functools import wraps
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

# Helper function to check if user is logged in
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Helper function to check user role
def role_required(allowed_roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            
            users = load_data('users')
            user = next((u for u in users if u['id'] == session['user_id']), None)
            
            if not user or user.get('role') not in allowed_roles:
                flash('Access denied! You do not have permission to access this section.', 'error')
                return redirect(url_for('dashboard'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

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
        
        users = load_data('users')
        user = next((u for u in users if u['username'] == username), None)
        
        if user and user.get('status') == 'active' and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['user_role'] = user.get('role', 'staff')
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
    medicines = load_data('medicines')
    sales = load_data('sales')
    users = load_data('users')
    
    # Get current user info
    current_user = next((u for u in users if u['id'] == session['user_id']), None)
    user_role = current_user.get('role', 'staff') if current_user else 'staff'
    
    total_medicines = len(medicines)
    low_stock = len([m for m in medicines if m['quantity'] < m.get('low_stock_threshold', 10)])
    expired_medicines = len([m for m in medicines if m['expiry_date'] < datetime.now().strftime('%Y-%m-%d')])
    near_expiry = len([m for m in medicines if datetime.strptime(m['expiry_date'], '%Y-%m-%d') <= datetime.now() + timedelta(days=30) and m['expiry_date'] >= datetime.now().strftime('%Y-%m-%d')])
    
    # Today's sales
    today = datetime.now().strftime('%Y-%m-%d')
    today_sales = [s for s in sales if s['date'][:10] == today]
    today_revenue = sum(s['total_amount'] for s in today_sales)
    
    recent_sales = sorted(sales, key=lambda x: x['date'], reverse=True)[:5]
    
    return render_template('dashboard.html', 
                         total_medicines=total_medicines,
                         low_stock=low_stock,
                         expired_medicines=expired_medicines,
                         near_expiry=near_expiry,
                         today_revenue=today_revenue,
                         recent_sales=recent_sales,
                         user_role=user_role,
                         now=datetime.now())

# Medicine Search API
@app.route('/api/search_medicines')
@login_required
def search_medicines():
    query = request.args.get('q', '').lower()
    category = request.args.get('category', '')
    
    medicines = load_data('medicines')
    
    if query:
        medicines = [m for m in medicines if 
                    query in m['name'].lower() or 
                    query in m.get('brand', '').lower() or
                    query in m.get('manufacturer', '').lower()]
    
    if category:
        medicines = [m for m in medicines if m.get('category', '') == category]
    
    # Add availability status
    for medicine in medicines:
        medicine['available'] = medicine['quantity'] > 0 and medicine['expiry_date'] >= datetime.now().strftime('%Y-%m-%d')
        medicine['status'] = 'Available' if medicine['available'] else 'Out of Stock' if medicine['quantity'] == 0 else 'Expired'
    
    return jsonify(medicines)

# Medicine Management
@app.route('/medicines')
@login_required
def medicines():
    medicines = load_data('medicines')
    categories = list(set([m.get('category', 'General') for m in medicines]))
    return render_template('medicines.html', medicines=medicines, categories=categories)

@app.route('/search_medicines')
@login_required
def search_medicines_page():
    return render_template('search_medicines.html')

@app.route('/add_medicine', methods=['GET', 'POST'])
@login_required
def add_medicine():
    if request.method == 'POST':
        medicines = load_data('medicines')
        
        medicine_data = {
            'id': get_next_id(medicines),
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
            'created_at': datetime.now().isoformat()
        }
        
        medicines.append(medicine_data)
        save_data('medicines', medicines)
        flash('Medicine added successfully!', 'success')
        return redirect(url_for('medicines'))
    
    suppliers = load_data('suppliers')
    categories = ['Tablet', 'Syrup', 'Injection', 'Capsule', 'Ointment', 'Drops', 'Powder', 'Other']
    return render_template('add_medicine.html', suppliers=suppliers, categories=categories)

@app.route('/edit_medicine/<int:medicine_id>', methods=['GET', 'POST'])
@login_required
def edit_medicine(medicine_id):
    medicines = load_data('medicines')
    medicine = next((m for m in medicines if m['id'] == medicine_id), None)
    
    if request.method == 'POST':
        medicine.update({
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
            'updated_at': datetime.now().isoformat()
        })
        
        save_data('medicines', medicines)
        flash('Medicine updated successfully!', 'success')
        return redirect(url_for('medicines'))
    
    suppliers = load_data('suppliers')
    categories = ['Tablet', 'Syrup', 'Injection', 'Capsule', 'Ointment', 'Drops', 'Powder', 'Other']
    return render_template('edit_medicine.html', medicine=medicine, suppliers=suppliers, categories=categories)

@app.route('/delete_medicine/<int:medicine_id>')
@login_required
def delete_medicine(medicine_id):
    medicines = load_data('medicines')
    medicines = [m for m in medicines if m['id'] != medicine_id]
    save_data('medicines', medicines)
    flash('Medicine deleted successfully!', 'success')
    return redirect(url_for('medicines'))

# Sales Management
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
        total_gst = 0
        
        medicine_ids = request.form.getlist('medicine_id')
        quantities = request.form.getlist('quantity')
        
        for i, medicine_id in enumerate(medicine_ids):
            if medicine_id and quantities[i]:
                medicine = next((m for m in medicines if m['id'] == int(medicine_id)), None)
                quantity = int(quantities[i])
                
                if medicine and medicine['quantity'] >= quantity:
                    if medicine['expiry_date'] >= datetime.now().strftime('%Y-%m-%d'):
                        item_price = medicine['price'] * quantity
                        gst_amount = (item_price * medicine.get('gst_rate', 18)) / 100
                        item_total = item_price + gst_amount
                        
                        items.append({
                            'medicine_id': medicine_id,
                            'medicine_name': medicine['name'],
                            'quantity': quantity,
                            'price': medicine['price'],
                            'gst_rate': medicine.get('gst_rate', 18),
                            'gst_amount': gst_amount,
                            'total': item_total
                        })
                        total_amount += item_total
                        total_gst += gst_amount
                        
                        # Update stock
                        medicine['quantity'] -= quantity
                    else:
                        flash(f'Medicine {medicine["name"]} is expired!', 'error')
                        return redirect(url_for('new_sale'))
                else:
                    flash(f'Not enough stock for {medicine["name"]}!', 'error')
                    return redirect(url_for('new_sale'))
        
        if items:
            discount = float(request.form.get('discount', 0))
            final_amount = total_amount - discount
            
            sale_data = {
                'id': get_next_id(sales),
                'customer_name': request.form['customer_name'],
                'customer_phone': request.form.get('customer_phone', ''),
                'items': items,
                'subtotal': total_amount - total_gst,
                'total_gst': total_gst,
                'discount': discount,
                'total_amount': final_amount,
                'date': datetime.now().isoformat(),
                'created_by': session['user_id']
            }
            
            sales.append(sale_data)
            save_data('sales', sales)
            save_data('medicines', medicines)
            flash('Sale completed successfully!', 'success')
            return redirect(url_for('print_invoice', sale_id=sale_data['id']))
    
    medicines = [m for m in load_data('medicines') if m['quantity'] > 0 and m['expiry_date'] >= datetime.now().strftime('%Y-%m-%d')]
    return render_template('new_sale.html', medicines=medicines)

@app.route('/print_invoice/<int:sale_id>')
@login_required
def print_invoice(sale_id):
    sales = load_data('sales')
    sale = next((s for s in sales if s['id'] == sale_id), None)
    return render_template('invoice.html', sale=sale)

# Supplier Management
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

@app.route('/edit_supplier/<int:supplier_id>', methods=['GET', 'POST'])
@login_required
def edit_supplier(supplier_id):
    suppliers = load_data('suppliers')
    supplier = next((s for s in suppliers if s['id'] == supplier_id), None)
    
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
        flash('Supplier updated successfully!', 'success')
        return redirect(url_for('suppliers'))
    
    return render_template('edit_supplier.html', supplier=supplier)

@app.route('/delete_supplier/<int:supplier_id>')
@login_required
def delete_supplier(supplier_id):
    suppliers = load_data('suppliers')
    suppliers = [s for s in suppliers if s['id'] != supplier_id]
    save_data('suppliers', suppliers)
    flash('Supplier deleted successfully!', 'success')
    return redirect(url_for('suppliers'))

# Reports
@app.route('/reports')
@role_required(['admin', 'manager'])
def reports():
    return render_template('reports.html')

@app.route('/sales_report')
@role_required(['admin', 'manager'])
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

@app.route('/stock_report')
@role_required(['admin', 'manager'])
def stock_report():
    medicines = load_data('medicines')
    low_stock = [m for m in medicines if m['quantity'] < m.get('low_stock_threshold', 10)]
    expired = [m for m in medicines if m['expiry_date'] < datetime.now().strftime('%Y-%m-%d')]
    near_expiry = [m for m in medicines if datetime.strptime(m['expiry_date'], '%Y-%m-%d') <= datetime.now() + timedelta(days=30) and m['expiry_date'] >= datetime.now().strftime('%Y-%m-%d')]
    
    # Calculate total stock value
    total_value = sum(m['price'] * m['quantity'] for m in medicines)
    
    return render_template('stock_report.html', 
                         medicines=medicines,
                         low_stock=low_stock,
                         expired=expired,
                         near_expiry=near_expiry,
                         total_value=total_value)

@app.route('/expiry_report')
@role_required(['admin', 'manager'])
def expiry_report():
    medicines = load_data('medicines')
    expired = [m for m in medicines if m['expiry_date'] < datetime.now().strftime('%Y-%m-%d')]
    near_expiry = [m for m in medicines if datetime.strptime(m['expiry_date'], '%Y-%m-%d') <= datetime.now() + timedelta(days=30) and m['expiry_date'] >= datetime.now().strftime('%Y-%m-%d')]
    
    # Calculate total values
    total_expired_value = sum(m['price'] * m['quantity'] for m in expired)
    total_near_expiry_value = sum(m['price'] * m['quantity'] for m in near_expiry)
    
    return render_template('expiry_report.html', 
                         expired=expired, 
                         near_expiry=near_expiry,
                         total_expired_value=total_expired_value,
                         total_near_expiry_value=total_near_expiry_value,
                         now=datetime.now())

# Purchase Management
@app.route('/purchases')
@role_required(['admin', 'manager'])
def purchases():
    purchases = load_data('purchases')
    suppliers = load_data('suppliers')
    medicines = load_data('medicines')
    
    # Add medicine names to purchases
    for purchase in purchases:
        medicine = next((m for m in medicines if m['id'] == purchase['medicine_id']), None)
        if medicine:
            purchase['medicine_name'] = medicine['name']
    
    return render_template('purchases.html', purchases=sorted(purchases, key=lambda x: x['date'], reverse=True), suppliers=suppliers)

@app.route('/add_purchase', methods=['GET', 'POST'])
@role_required(['admin', 'manager'])
def add_purchase():
    if request.method == 'POST':
        purchases = load_data('purchases')
        medicines = load_data('medicines')
        
        purchase_data = {
            'id': get_next_id(purchases),
            'supplier_id': int(request.form['supplier_id']),
            'medicine_id': int(request.form['medicine_id']),
            'quantity': int(request.form['quantity']),
            'purchase_price': float(request.form['purchase_price']),
            'total_cost': float(request.form['purchase_price']) * int(request.form['quantity']),
            'date': request.form['date'],
            'invoice_number': request.form.get('invoice_number', ''),
            'created_at': datetime.now().isoformat(),
            'created_by': session['user_id']
        }
        
        # Update medicine stock and purchase price
        medicine = next((m for m in medicines if m['id'] == int(request.form['medicine_id'])), None)
        if medicine:
            medicine['quantity'] += int(request.form['quantity'])
            medicine['purchase_price'] = float(request.form['purchase_price'])
            save_data('medicines', medicines)
        
        purchases.append(purchase_data)
        save_data('purchases', purchases)
        flash('Purchase added successfully!', 'success')
        return redirect(url_for('purchases'))
    
    suppliers = load_data('suppliers')
    medicines = load_data('medicines')
    return render_template('add_purchase.html', suppliers=suppliers, medicines=medicines)

@app.route('/supplier_history/<int:supplier_id>')
@login_required
def supplier_history(supplier_id):
    purchases = load_data('purchases')
    medicines = load_data('medicines')
    suppliers = load_data('suppliers')
    sales = load_data('sales')
    
    supplier = next((s for s in suppliers if s['id'] == supplier_id), None)
    supplier_purchases = [p for p in purchases if p['supplier_id'] == supplier_id]
    
    # Calculate profit for each purchase
    for purchase in supplier_purchases:
        medicine = next((m for m in medicines if m['id'] == purchase['medicine_id']), None)
        if medicine:
            purchase['medicine_name'] = medicine['name']
            purchase['selling_price'] = medicine['price']
            purchase['profit_per_unit'] = medicine['price'] - purchase['purchase_price']
            purchase['total_profit_potential'] = purchase['profit_per_unit'] * purchase['quantity']
            purchase['profit_margin'] = ((medicine['price'] - purchase['purchase_price']) / purchase['purchase_price'] * 100) if purchase['purchase_price'] > 0 else 0
    
    return render_template('supplier_history.html', 
                         supplier=supplier, 
                         purchases=supplier_purchases,
                         total_purchases=len(supplier_purchases),
                         total_cost=sum(p['total_cost'] for p in supplier_purchases),
                         total_profit_potential=sum(p.get('total_profit_potential', 0) for p in supplier_purchases))

@app.route('/sales_analytics')
@login_required
def sales_analytics():
    sales = load_data('sales')
    
    # Group sales by month
    monthly_sales = {}
    for sale in sales:
        month_key = sale['date'][:7]  # YYYY-MM format
        if month_key not in monthly_sales:
            monthly_sales[month_key] = {'count': 0, 'revenue': 0}
        monthly_sales[month_key]['count'] += 1
        monthly_sales[month_key]['revenue'] += sale['total_amount']
    
    # Sort by month
    sorted_months = sorted(monthly_sales.items())
    
    return render_template('sales_analytics.html', monthly_sales=sorted_months)

# User Management
@app.route('/users')
@role_required(['admin'])
def users():
    users = load_data('users')
    return render_template('users.html', users=users)

@app.route('/add_user', methods=['GET', 'POST'])
@role_required(['admin'])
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
            'full_name': request.form.get('full_name', ''),
            'email': request.form.get('email', ''),
            'role': request.form.get('role', 'staff'),
            'status': 'active',
            'created_at': datetime.now().isoformat(),
            'created_by': session['user_id']
        }
        
        users.append(user_data)
        save_data('users', users)
        flash('User added successfully!', 'success')
        return redirect(url_for('users'))
    
    return render_template('add_user.html')

@app.route('/edit_user/<int:user_id>', methods=['GET', 'POST'])
@role_required(['admin'])
def edit_user(user_id):
    users = load_data('users')
    user = next((u for u in users if u['id'] == user_id), None)
    
    if not user:
        flash('User not found!', 'error')
        return redirect(url_for('users'))
    
    if request.method == 'POST':
        # Check if username already exists (excluding current user)
        if any(u['username'] == request.form['username'] and u['id'] != user_id for u in users):
            flash('Username already exists!', 'error')
            return render_template('edit_user.html', user=user)
        
        user.update({
            'username': request.form['username'],
            'full_name': request.form.get('full_name', ''),
            'email': request.form.get('email', ''),
            'role': request.form.get('role', 'staff'),
            'status': request.form.get('status', 'active'),
            'updated_at': datetime.now().isoformat(),
            'updated_by': session['user_id']
        })
        
        # Update password if provided
        if request.form.get('password'):
            user['password'] = generate_password_hash(request.form['password'])
        
        save_data('users', users)
        flash('User updated successfully!', 'success')
        return redirect(url_for('users'))
    
    return render_template('edit_user.html', user=user)

# Initialize admin user
@app.route('/init_admin')
def init_admin():
    users = load_data('users')
    admin = next((u for u in users if u['username'] == 'admin'), None)
    
    if not admin:
        admin_data = {
            'id': get_next_id(users),
            'username': 'admin',
            'password': generate_password_hash('admin123'),
            'full_name': 'System Administrator',
            'email': 'admin@medicalstore.com',
            'role': 'admin',
            'status': 'active',
            'created_at': datetime.now().isoformat()
        }
        users.append(admin_data)
        save_data('users', users)
        return 'Admin user created successfully! Username: admin, Password: admin123'
    return 'Admin user already exists!'

# PDF Generation Routes
@app.route('/download_sales_report_pdf')
@login_required
def download_sales_report_pdf():
    start_date = request.args.get('start_date', (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
    end_date = request.args.get('end_date', datetime.now().strftime('%Y-%m-%d'))
    
    sales = load_data('sales')
    filtered_sales = [s for s in sales if start_date <= s['date'][:10] <= end_date]
    total_sales = sum(sale['total_amount'] for sale in filtered_sales)
    
    if PDF_AVAILABLE:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], alignment=1, spaceAfter=30)
        story.append(Paragraph('Medical Store Management System', title_style))
        story.append(Paragraph(f'Sales Report ({start_date} to {end_date})', styles['Heading2']))
        story.append(Spacer(1, 20))
        
        # Summary
        summary_data = [
            ['Total Sales', str(len(filtered_sales))],
            ['Total Revenue', f'₹{total_sales:.2f}'],
            ['Date Range', f'{start_date} to {end_date}']
        ]
        summary_table = Table(summary_data)
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 30))
        
        # Sales table
        if filtered_sales:
            data = [['Date', 'Customer', 'Items', 'Total Amount']]
            for sale in filtered_sales:
                data.append([
                    sale['date'][:10],
                    sale['customer_name'],
                    str(len(sale['items'])),
                    f"₹{sale['total_amount']:.2f}"
                ])
            
            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(table)
        
        doc.build(story)
        buffer.seek(0)
        
        response = make_response(buffer.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=sales_report_{start_date}_to_{end_date}.pdf'
        return response
    else:
        flash('PDF generation not available. Please install reportlab: pip install reportlab', 'error')
        return redirect(url_for('sales_report'))

@app.route('/download_stock_report_pdf')
@login_required
def download_stock_report_pdf():
    medicines = load_data('medicines')
    low_stock = [m for m in medicines if m['quantity'] < m.get('low_stock_threshold', 10)]
    expired = [m for m in medicines if m['expiry_date'] < datetime.now().strftime('%Y-%m-%d')]
    total_value = sum(m['price'] * m['quantity'] for m in medicines)
    
    if PDF_AVAILABLE:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], alignment=1, spaceAfter=30)
        story.append(Paragraph('Medical Store Management System', title_style))
        story.append(Paragraph('Stock Report', styles['Heading2']))
        story.append(Spacer(1, 20))
        
        # Summary
        summary_data = [
            ['Total Medicines', str(len(medicines))],
            ['Low Stock', str(len(low_stock))],
            ['Expired', str(len(expired))],
            ['Total Value', f'₹{total_value:.2f}']
        ]
        summary_table = Table(summary_data)
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 30))
        
        # Stock table
        if medicines:
            data = [['Medicine', 'Batch', 'Expiry', 'Quantity', 'Price', 'Value']]
            for medicine in medicines[:50]:  # Limit to 50 for PDF
                data.append([
                    medicine['name'][:20],
                    medicine['batch_number'],
                    medicine['expiry_date'],
                    str(medicine['quantity']),
                    f"₹{medicine['price']:.2f}",
                    f"₹{medicine['price'] * medicine['quantity']:.2f}"
                ])
            
            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(table)
        
        doc.build(story)
        buffer.seek(0)
        
        response = make_response(buffer.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=stock_report_{datetime.now().strftime("%Y%m%d")}.pdf'
        return response
    else:
        flash('PDF generation not available. Please install reportlab: pip install reportlab', 'error')
        return redirect(url_for('stock_report'))

# Excel Export Routes
@app.route('/export_sales_excel')
@role_required(['admin', 'manager'])
def export_sales_excel():
    import csv
    from io import StringIO
    
    start_date = request.args.get('start_date', (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
    end_date = request.args.get('end_date', datetime.now().strftime('%Y-%m-%d'))
    
    sales = load_data('sales')
    filtered_sales = [s for s in sales if start_date <= s['date'][:10] <= end_date]
    
    output = StringIO()
    writer = csv.writer(output)
    
    # Headers
    writer.writerow(['Date', 'Customer Name', 'Phone', 'Items Count', 'Subtotal', 'GST', 'Discount', 'Total Amount'])
    
    # Data
    for sale in filtered_sales:
        writer.writerow([
            sale['date'][:10],
            sale['customer_name'],
            sale.get('customer_phone', ''),
            len(sale['items']),
            f"{sale.get('subtotal', 0):.2f}",
            f"{sale.get('total_gst', 0):.2f}",
            f"{sale.get('discount', 0):.2f}",
            f"{sale['total_amount']:.2f}"
        ])
    
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = f'attachment; filename=sales_report_{start_date}_to_{end_date}.csv'
    return response

@app.route('/export_stock_excel')
@role_required(['admin', 'manager'])
def export_stock_excel():
    import csv
    from io import StringIO
    
    medicines = load_data('medicines')
    
    output = StringIO()
    writer = csv.writer(output)
    
    # Headers
    writer.writerow(['Medicine Name', 'Brand', 'Category', 'Batch Number', 'Expiry Date', 'Quantity', 'Price', 'MRP', 'Total Value', 'Status'])
    
    # Data
    for medicine in medicines:
        status = 'Expired' if medicine['expiry_date'] < datetime.now().strftime('%Y-%m-%d') else 'Low Stock' if medicine['quantity'] < medicine.get('low_stock_threshold', 10) else 'In Stock'
        writer.writerow([
            medicine['name'],
            medicine.get('brand', ''),
            medicine.get('category', ''),
            medicine['batch_number'],
            medicine['expiry_date'],
            medicine['quantity'],
            f"{medicine['price']:.2f}",
            f"{medicine.get('mrp', medicine['price']):.2f}",
            f"{medicine['price'] * medicine['quantity']:.2f}",
            status
        ])
    
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = f'attachment; filename=stock_report_{datetime.now().strftime("%Y%m%d")}.csv'
    return response

# Test login credentials
@app.route('/test_login')
def test_login():
    users = load_data('users')
    test_results = []
    
    test_credentials = [
        ('admin', 'admin123'),
        ('manager', 'manager123'),
        ('staff', 'staff123')
    ]
    
    for username, password in test_credentials:
        user = next((u for u in users if u['username'] == username), None)
        if user:
            password_valid = check_password_hash(user['password'], password)
            status_active = user.get('status') == 'active'
            test_results.append({
                'username': username,
                'user_found': True,
                'password_valid': password_valid,
                'status_active': status_active,
                'can_login': password_valid and status_active
            })
        else:
            test_results.append({
                'username': username,
                'user_found': False,
                'password_valid': False,
                'status_active': False,
                'can_login': False
            })
    
    return f'<pre>{json.dumps(test_results, indent=2)}</pre>'

if __name__ == '__main__':
    app.run(debug=True)