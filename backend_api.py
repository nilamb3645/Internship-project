from flask import Flask, request, jsonify, session
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import json
import os
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'medical_store_api_key_2024'
CORS(app, supports_credentials=True)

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
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function

# Authentication API
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    users = load_data('users')
    user = next((u for u in users if u['username'] == username), None)
    
    if user and check_password_hash(user['password'], password):
        session['user_id'] = user['id']
        session['username'] = user['username']
        return jsonify({'success': True, 'message': 'Login successful', 'user': {'username': user['username']}})
    else:
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'})

@app.route('/api/check_auth', methods=['GET'])
def check_auth():
    if 'user_id' in session:
        return jsonify({'authenticated': True, 'username': session.get('username')})
    return jsonify({'authenticated': False}), 401

# Dashboard API
@app.route('/api/dashboard', methods=['GET'])
@login_required
def dashboard():
    medicines = load_data('medicines')
    sales = load_data('sales')
    
    total_medicines = len(medicines)
    low_stock = len([m for m in medicines if m['quantity'] < m.get('low_stock_threshold', 10)])
    expired_medicines = len([m for m in medicines if m['expiry_date'] < datetime.now().strftime('%Y-%m-%d')])
    near_expiry = len([m for m in medicines if datetime.strptime(m['expiry_date'], '%Y-%m-%d') <= datetime.now() + timedelta(days=30) and m['expiry_date'] >= datetime.now().strftime('%Y-%m-%d')])
    
    today = datetime.now().strftime('%Y-%m-%d')
    today_sales = [s for s in sales if s['date'][:10] == today]
    today_revenue = sum(s['total_amount'] for s in today_sales)
    
    recent_sales = sorted(sales, key=lambda x: x['date'], reverse=True)[:5]
    
    return jsonify({
        'total_medicines': total_medicines,
        'low_stock': low_stock,
        'expired_medicines': expired_medicines,
        'near_expiry': near_expiry,
        'today_revenue': today_revenue,
        'recent_sales': recent_sales
    })

# Medicines API
@app.route('/api/medicines', methods=['GET'])
@login_required
def get_medicines():
    medicines = load_data('medicines')
    return jsonify(medicines)

@app.route('/api/medicines', methods=['POST'])
@login_required
def add_medicine():
    data = request.get_json()
    medicines = load_data('medicines')
    
    medicine_data = {
        'id': get_next_id(medicines),
        'name': data['name'],
        'brand': data.get('brand', ''),
        'category': data.get('category', 'General'),
        'manufacturer': data.get('manufacturer', ''),
        'batch_number': data['batch_number'],
        'expiry_date': data['expiry_date'],
        'price': float(data['price']),
        'purchase_price': float(data.get('purchase_price') or 0),
        'mrp': float(data.get('mrp') or data['price']),
        'quantity': int(data['quantity']),
        'low_stock_threshold': int(data.get('low_stock_threshold', 10)),
        'supplier_id': data['supplier_id'],
        'gst_rate': float(data.get('gst_rate') or 18),
        'created_at': datetime.now().isoformat()
    }
    
    medicines.append(medicine_data)
    save_data('medicines', medicines)
    return jsonify({'success': True, 'message': 'Medicine added successfully', 'medicine': medicine_data})

@app.route('/api/medicines/<int:medicine_id>', methods=['PUT'])
@login_required
def update_medicine(medicine_id):
    data = request.get_json()
    medicines = load_data('medicines')
    medicine = next((m for m in medicines if m['id'] == medicine_id), None)
    
    if not medicine:
        return jsonify({'error': 'Medicine not found'}), 404
    
    medicine.update({
        'name': data['name'],
        'brand': data.get('brand', ''),
        'category': data.get('category', 'General'),
        'manufacturer': data.get('manufacturer', ''),
        'batch_number': data['batch_number'],
        'expiry_date': data['expiry_date'],
        'price': float(data['price']),
        'purchase_price': float(data.get('purchase_price') or 0),
        'mrp': float(data.get('mrp') or data['price']),
        'quantity': int(data['quantity']),
        'low_stock_threshold': int(data.get('low_stock_threshold', 10)),
        'supplier_id': data['supplier_id'],
        'gst_rate': float(data.get('gst_rate') or 18),
        'updated_at': datetime.now().isoformat()
    })
    
    save_data('medicines', medicines)
    return jsonify({'success': True, 'message': 'Medicine updated successfully', 'medicine': medicine})

@app.route('/api/medicines/<int:medicine_id>', methods=['DELETE'])
@login_required
def delete_medicine(medicine_id):
    medicines = load_data('medicines')
    medicines = [m for m in medicines if m['id'] != medicine_id]
    save_data('medicines', medicines)
    return jsonify({'success': True, 'message': 'Medicine deleted successfully'})

# Suppliers API
@app.route('/api/suppliers', methods=['GET'])
@login_required
def get_suppliers():
    suppliers = load_data('suppliers')
    return jsonify(suppliers)

@app.route('/api/suppliers', methods=['POST'])
@login_required
def add_supplier():
    data = request.get_json()
    suppliers = load_data('suppliers')
    
    supplier_data = {
        'id': get_next_id(suppliers),
        'name': data['name'],
        'contact_person': data['contact_person'],
        'phone': data['phone'],
        'email': data['email'],
        'address': data['address'],
        'created_at': datetime.now().isoformat()
    }
    
    suppliers.append(supplier_data)
    save_data('suppliers', suppliers)
    return jsonify({'success': True, 'message': 'Supplier added successfully', 'supplier': supplier_data})

# Sales API
@app.route('/api/sales', methods=['GET'])
@login_required
def get_sales():
    sales = load_data('sales')
    return jsonify(sorted(sales, key=lambda x: x['date'], reverse=True))

@app.route('/api/sales', methods=['POST'])
@login_required
def create_sale():
    data = request.get_json()
    medicines = load_data('medicines')
    sales = load_data('sales')
    
    items = []
    total_amount = 0
    total_gst = 0
    
    for item_data in data['items']:
        medicine = next((m for m in medicines if m['id'] == int(item_data['medicine_id'])), None)
        quantity = int(item_data['quantity'])
        
        if medicine and medicine['quantity'] >= quantity:
            if medicine['expiry_date'] >= datetime.now().strftime('%Y-%m-%d'):
                item_price = medicine['price'] * quantity
                gst_amount = (item_price * medicine.get('gst_rate', 18)) / 100
                item_total = item_price + gst_amount
                
                items.append({
                    'medicine_id': item_data['medicine_id'],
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
                return jsonify({'error': f'Medicine {medicine["name"]} is expired!'}), 400
        else:
            return jsonify({'error': f'Not enough stock for medicine ID {item_data["medicine_id"]}!'}), 400
    
    if items:
        discount = float(data.get('discount', 0))
        final_amount = total_amount - discount
        
        sale_data = {
            'id': get_next_id(sales),
            'customer_name': data['customer_name'],
            'customer_phone': data.get('customer_phone', ''),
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
        return jsonify({'success': True, 'message': 'Sale completed successfully', 'sale': sale_data})
    
    return jsonify({'error': 'No valid items in sale'}), 400

# Initialize admin user
@app.route('/api/init_admin', methods=['POST'])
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
        return jsonify({'success': True, 'message': 'Admin user created successfully'})
    return jsonify({'success': False, 'message': 'Admin user already exists'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)