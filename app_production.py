import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from functools import wraps
import secrets

# Production Flask App
app = Flask(__name__)

# Production Configuration
class ProductionConfig:
    SECRET_KEY = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
    DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'production_data', 'medical_store.db')
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file upload
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)

app.config.from_object(ProductionConfig)

# Create production data directory
os.makedirs(os.path.dirname(app.config['DATABASE_PATH']), exist_ok=True)
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Database Schema and Connection
def get_db_connection():
    conn = sqlite3.connect(app.config['DATABASE_PATH'])
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Initialize SQLite database with proper schema"""
    conn = get_db_connection()
    
    # Users table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'admin',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP,
            is_active BOOLEAN DEFAULT 1
        )
    ''')
    
    # Suppliers table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            contact_person TEXT,
            phone TEXT,
            email TEXT,
            address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1
        )
    ''')
    
    # Medicines table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS medicines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            brand TEXT,
            category TEXT DEFAULT 'General',
            manufacturer TEXT,
            batch_number TEXT NOT NULL,
            expiry_date DATE NOT NULL,
            price DECIMAL(10,2) NOT NULL,
            purchase_price DECIMAL(10,2) DEFAULT 0,
            mrp DECIMAL(10,2),
            quantity INTEGER NOT NULL DEFAULT 0,
            low_stock_threshold INTEGER DEFAULT 10,
            supplier_id INTEGER,
            gst_rate DECIMAL(5,2) DEFAULT 18.00,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1,
            FOREIGN KEY (supplier_id) REFERENCES suppliers (id)
        )
    ''')
    
    # Sales table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            customer_phone TEXT,
            subtotal DECIMAL(10,2) NOT NULL,
            total_gst DECIMAL(10,2) DEFAULT 0,
            discount DECIMAL(10,2) DEFAULT 0,
            total_amount DECIMAL(10,2) NOT NULL,
            payment_method TEXT DEFAULT 'Cash',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_by INTEGER,
            FOREIGN KEY (created_by) REFERENCES users (id)
        )
    ''')
    
    # Sale items table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS sale_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sale_id INTEGER NOT NULL,
            medicine_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price DECIMAL(10,2) NOT NULL,
            gst_rate DECIMAL(5,2) DEFAULT 18.00,
            gst_amount DECIMAL(10,2) DEFAULT 0,
            total_amount DECIMAL(10,2) NOT NULL,
            FOREIGN KEY (sale_id) REFERENCES sales (id),
            FOREIGN KEY (medicine_id) REFERENCES medicines (id)
        )
    ''')
    
    # Purchases table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS purchases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER NOT NULL,
            medicine_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            purchase_price DECIMAL(10,2) NOT NULL,
            total_cost DECIMAL(10,2) NOT NULL,
            invoice_number TEXT,
            purchase_date DATE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_by INTEGER,
            FOREIGN KEY (supplier_id) REFERENCES suppliers (id),
            FOREIGN KEY (medicine_id) REFERENCES medicines (id),
            FOREIGN KEY (created_by) REFERENCES users (id)
        )
    ''')
    
    # Create indexes for better performance
    conn.execute('CREATE INDEX IF NOT EXISTS idx_medicines_name ON medicines(name)')
    conn.execute('CREATE INDEX IF NOT EXISTS idx_medicines_expiry ON medicines(expiry_date)')
    conn.execute('CREATE INDEX IF NOT EXISTS idx_sales_date ON sales(created_at)')
    conn.execute('CREATE INDEX IF NOT EXISTS idx_medicines_quantity ON medicines(quantity)')
    
    conn.commit()
    conn.close()

# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute(
            'SELECT * FROM users WHERE username = ? AND is_active = 1', 
            (username,)
        ).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session.permanent = True
            session['user_id'] = user['id']
            session['username'] = user['username']
            
            # Update last login
            conn = get_db_connection()
            conn.execute(
                'UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?',
                (user['id'],)
            )
            conn.commit()
            conn.close()
            
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password!', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    session.clear()
    flash('You have been logged out successfully!', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db_connection()
    
    # Get statistics
    total_medicines = conn.execute('SELECT COUNT(*) as count FROM medicines WHERE is_active = 1').fetchone()['count']
    low_stock = conn.execute('SELECT COUNT(*) as count FROM medicines WHERE quantity < low_stock_threshold AND is_active = 1').fetchone()['count']
    expired_medicines = conn.execute('SELECT COUNT(*) as count FROM medicines WHERE expiry_date < date("now") AND is_active = 1').fetchone()['count']
    near_expiry = conn.execute('SELECT COUNT(*) as count FROM medicines WHERE expiry_date BETWEEN date("now") AND date("now", "+30 days") AND is_active = 1').fetchone()['count']
    
    # Today's sales
    today_revenue = conn.execute(
        'SELECT COALESCE(SUM(total_amount), 0) as revenue FROM sales WHERE date(created_at) = date("now")'
    ).fetchone()['revenue']
    
    # Recent sales
    recent_sales = conn.execute('''
        SELECT s.*, u.username as created_by_name 
        FROM sales s 
        LEFT JOIN users u ON s.created_by = u.id 
        ORDER BY s.created_at DESC 
        LIMIT 5
    ''').fetchall()
    
    conn.close()
    
    return render_template('dashboard.html',
                         total_medicines=total_medicines,
                         low_stock=low_stock,
                         expired_medicines=expired_medicines,
                         near_expiry=near_expiry,
                         today_revenue=float(today_revenue),
                         recent_sales=recent_sales,
                         now=datetime.now())

@app.route('/medicines')
@login_required
def medicines():
    conn = get_db_connection()
    medicines = conn.execute('''
        SELECT m.*, s.name as supplier_name 
        FROM medicines m 
        LEFT JOIN suppliers s ON m.supplier_id = s.id 
        WHERE m.is_active = 1 
        ORDER BY m.name
    ''').fetchall()
    
    categories = conn.execute('SELECT DISTINCT category FROM medicines WHERE is_active = 1').fetchall()
    conn.close()
    
    return render_template('medicines.html', medicines=medicines, categories=categories)

@app.route('/add_medicine', methods=['GET', 'POST'])
@login_required
def add_medicine():
    if request.method == 'POST':
        conn = get_db_connection()
        
        conn.execute('''
            INSERT INTO medicines (name, brand, category, manufacturer, batch_number, 
                                 expiry_date, price, purchase_price, mrp, quantity, 
                                 low_stock_threshold, supplier_id, gst_rate)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            request.form['name'],
            request.form.get('brand', ''),
            request.form.get('category', 'General'),
            request.form.get('manufacturer', ''),
            request.form['batch_number'],
            request.form['expiry_date'],
            float(request.form['price']),
            float(request.form.get('purchase_price') or 0),
            float(request.form.get('mrp') or request.form['price']),
            int(request.form['quantity']),
            int(request.form.get('low_stock_threshold', 10)),
            int(request.form['supplier_id']) if request.form['supplier_id'] else None,
            float(request.form.get('gst_rate') or 18)
        ))
        
        conn.commit()
        conn.close()
        
        flash('Medicine added successfully!', 'success')
        return redirect(url_for('medicines'))
    
    conn = get_db_connection()
    suppliers = conn.execute('SELECT * FROM suppliers WHERE is_active = 1 ORDER BY name').fetchall()
    conn.close()
    
    categories = ['Tablet', 'Syrup', 'Injection', 'Capsule', 'Ointment', 'Drops', 'Powder', 'Other']
    return render_template('add_medicine.html', suppliers=suppliers, categories=categories)

@app.route('/suppliers')
@login_required
def suppliers():
    conn = get_db_connection()
    suppliers = conn.execute('SELECT * FROM suppliers WHERE is_active = 1 ORDER BY name').fetchall()
    conn.close()
    
    return render_template('suppliers.html', suppliers=suppliers)

@app.route('/sales')
@login_required
def sales():
    conn = get_db_connection()
    sales = conn.execute('''
        SELECT s.*, u.username as created_by_name 
        FROM sales s 
        LEFT JOIN users u ON s.created_by = u.id 
        ORDER BY s.created_at DESC
    ''').fetchall()
    conn.close()
    
    return render_template('sales.html', sales=sales)

@app.route('/reports')
@login_required
def reports():
    return render_template('reports.html')

# API Routes for AJAX
@app.route('/api/low_stock')
@login_required
def api_low_stock():
    conn = get_db_connection()
    medicines = conn.execute('''
        SELECT * FROM medicines 
        WHERE quantity < low_stock_threshold AND is_active = 1 
        ORDER BY quantity ASC
    ''').fetchall()
    conn.close()
    
    return jsonify([dict(medicine) for medicine in medicines])

@app.route('/api/expired_medicines')
@login_required
def api_expired_medicines():
    conn = get_db_connection()
    medicines = conn.execute('''
        SELECT * FROM medicines 
        WHERE expiry_date < date("now") AND is_active = 1 
        ORDER BY expiry_date ASC
    ''').fetchall()
    conn.close()
    
    return jsonify([dict(medicine) for medicine in medicines])

# Initialize admin user
def create_admin_user():
    conn = get_db_connection()
    admin = conn.execute('SELECT * FROM users WHERE username = ?', ('admin',)).fetchone()
    
    if not admin:
        password_hash = generate_password_hash('admin123')
        conn.execute(
            'INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
            ('admin', password_hash, 'admin')
        )
        conn.commit()
        print("Admin user created: admin/admin123")
    
    conn.close()

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

if __name__ == '__main__':
    print("Initializing Production Medical Store Management System...")
    
    # Initialize database
    init_database()
    print("Database initialized")
    
    # Create admin user
    create_admin_user()
    
    print("System ready!")
    print("Database: SQLite (production_data/medical_store.db)")
    print("Login: admin/admin123")
    print("Access: http://localhost:8000")
    
    # Production server settings
    app.run(
        host='0.0.0.0',
        port=8000,
        debug=False,
        threaded=True
    )