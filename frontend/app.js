const API_BASE = 'http://localhost:5000/api';

// Check authentication on page load
document.addEventListener('DOMContentLoaded', function() {
    checkAuth();
});

// Authentication functions
async function checkAuth() {
    try {
        const response = await fetch(`${API_BASE}/check_auth`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            document.getElementById('currentUser').textContent = data.username;
            showMainApp();
            loadDashboard();
        } else {
            showLogin();
        }
    } catch (error) {
        console.error('Auth check failed:', error);
        showLogin();
    }
}

document.getElementById('loginForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    
    try {
        const response = await fetch(`${API_BASE}/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            credentials: 'include',
            body: JSON.stringify({ username, password })
        });
        
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('currentUser').textContent = data.user.username;
            showMainApp();
            loadDashboard();
        } else {
            showMessage('loginMessage', data.message, 'danger');
        }
    } catch (error) {
        showMessage('loginMessage', 'Login failed. Please try again.', 'danger');
    }
});

async function logout() {
    try {
        await fetch(`${API_BASE}/logout`, {
            method: 'POST',
            credentials: 'include'
        });
        showLogin();
    } catch (error) {
        console.error('Logout failed:', error);
    }
}

// UI functions
function showLogin() {
    document.getElementById('loginSection').classList.remove('hidden');
    document.getElementById('mainApp').classList.add('hidden');
}

function showMainApp() {
    document.getElementById('loginSection').classList.add('hidden');
    document.getElementById('mainApp').classList.remove('hidden');
}

function showMessage(elementId, message, type) {
    const element = document.getElementById(elementId);
    element.innerHTML = `<div class="alert alert-${type}">${message}</div>`;
    setTimeout(() => {
        element.innerHTML = '';
    }, 5000);
}

function showSection(sectionName) {
    // Hide all sections
    const sections = ['dashboard', 'medicines', 'sales', 'suppliers'];
    sections.forEach(section => {
        document.getElementById(`${section}Section`).classList.add('hidden');
    });
    
    // Show selected section
    document.getElementById(`${sectionName}Section`).classList.remove('hidden');
    
    // Update active menu
    document.querySelectorAll('.sidebar a').forEach(link => {
        link.classList.remove('active');
    });
    event.target.classList.add('active');
    
    // Load section data
    switch(sectionName) {
        case 'dashboard':
            loadDashboard();
            break;
        case 'medicines':
            loadMedicines();
            break;
        case 'sales':
            loadSales();
            break;
        case 'suppliers':
            loadSuppliers();
            break;
    }
}

// Dashboard functions
async function loadDashboard() {
    try {
        const response = await fetch(`${API_BASE}/dashboard`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            displayDashboardStats(data);
            displayRecentSales(data.recent_sales);
        }
    } catch (error) {
        console.error('Failed to load dashboard:', error);
    }
}

function displayDashboardStats(data) {
    const statsHtml = `
        <div class="col-md-3">
            <div class="stat-card">
                <h3>${data.total_medicines}</h3>
                <p>Total Medicines</p>
            </div>
        </div>
        <div class="col-md-3">
            <div class="stat-card">
                <h3>${data.low_stock}</h3>
                <p>Low Stock</p>
            </div>
        </div>
        <div class="col-md-3">
            <div class="stat-card">
                <h3>${data.expired_medicines}</h3>
                <p>Expired</p>
            </div>
        </div>
        <div class="col-md-3">
            <div class="stat-card">
                <h3>₹${data.today_revenue.toFixed(2)}</h3>
                <p>Today's Revenue</p>
            </div>
        </div>
    `;
    document.getElementById('dashboardStats').innerHTML = statsHtml;
}

function displayRecentSales(sales) {
    if (sales.length === 0) {
        document.getElementById('recentSales').innerHTML = '<p>No recent sales</p>';
        return;
    }
    
    const salesHtml = sales.map(sale => `
        <div class="d-flex justify-content-between align-items-center border-bottom py-2">
            <div>
                <strong>${sale.customer_name}</strong><br>
                <small class="text-muted">${new Date(sale.date).toLocaleDateString()}</small>
            </div>
            <div class="text-end">
                <strong>₹${sale.total_amount.toFixed(2)}</strong><br>
                <small class="text-muted">${sale.items.length} items</small>
            </div>
        </div>
    `).join('');
    
    document.getElementById('recentSales').innerHTML = salesHtml;
}

// Medicines functions
async function loadMedicines() {
    try {
        const response = await fetch(`${API_BASE}/medicines`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const medicines = await response.json();
            displayMedicines(medicines);
        }
    } catch (error) {
        console.error('Failed to load medicines:', error);
    }
}

function displayMedicines(medicines) {
    if (medicines.length === 0) {
        document.getElementById('medicinesList').innerHTML = '<p>No medicines found</p>';
        return;
    }
    
    const medicinesHtml = `
        <div class="table-responsive">
            <table class="table table-striped">
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Brand</th>
                        <th>Category</th>
                        <th>Batch</th>
                        <th>Expiry</th>
                        <th>Price</th>
                        <th>Quantity</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    ${medicines.map(medicine => `
                        <tr>
                            <td>${medicine.name}</td>
                            <td>${medicine.brand || '-'}</td>
                            <td>${medicine.category || 'General'}</td>
                            <td>${medicine.batch_number}</td>
                            <td>${medicine.expiry_date}</td>
                            <td>₹${medicine.price.toFixed(2)}</td>
                            <td>
                                <span class="badge ${medicine.quantity < 10 ? 'bg-danger' : 'bg-success'}">
                                    ${medicine.quantity}
                                </span>
                            </td>
                            <td>
                                <button class="btn btn-sm btn-danger" onclick="deleteMedicine(${medicine.id})">
                                    Delete
                                </button>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
    `;
    
    document.getElementById('medicinesList').innerHTML = medicinesHtml;
}

async function showAddMedicineForm() {
    // Load suppliers for dropdown
    try {
        const response = await fetch(`${API_BASE}/suppliers`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const suppliers = await response.json();
            const supplierOptions = suppliers.map(supplier => 
                `<option value="${supplier.id}">${supplier.name}</option>`
            ).join('');
            document.getElementById('supplierSelect').innerHTML = 
                '<option value="">Select Supplier</option>' + supplierOptions;
        }
    } catch (error) {
        console.error('Failed to load suppliers:', error);
    }
    
    // Show modal
    const modal = new bootstrap.Modal(document.getElementById('medicineModal'));
    modal.show();
}

async function saveMedicine() {
    const form = document.getElementById('medicineForm');
    const formData = new FormData(form);
    const medicineData = Object.fromEntries(formData.entries());
    
    try {
        const response = await fetch(`${API_BASE}/medicines`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            credentials: 'include',
            body: JSON.stringify(medicineData)
        });
        
        const data = await response.json();
        
        if (data.success) {
            bootstrap.Modal.getInstance(document.getElementById('medicineModal')).hide();
            form.reset();
            loadMedicines();
            alert('Medicine added successfully!');
        } else {
            alert('Failed to add medicine: ' + data.message);
        }
    } catch (error) {
        console.error('Failed to save medicine:', error);
        alert('Failed to save medicine');
    }
}

async function deleteMedicine(medicineId) {
    if (confirm('Are you sure you want to delete this medicine?')) {
        try {
            const response = await fetch(`${API_BASE}/medicines/${medicineId}`, {
                method: 'DELETE',
                credentials: 'include'
            });
            
            const data = await response.json();
            
            if (data.success) {
                loadMedicines();
                alert('Medicine deleted successfully!');
            } else {
                alert('Failed to delete medicine');
            }
        } catch (error) {
            console.error('Failed to delete medicine:', error);
            alert('Failed to delete medicine');
        }
    }
}

// Sales functions
async function loadSales() {
    try {
        const response = await fetch(`${API_BASE}/sales`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const sales = await response.json();
            displaySales(sales);
        }
    } catch (error) {
        console.error('Failed to load sales:', error);
    }
}

function displaySales(sales) {
    if (sales.length === 0) {
        document.getElementById('salesList').innerHTML = '<p>No sales found</p>';
        return;
    }
    
    const salesHtml = `
        <div class="table-responsive">
            <table class="table table-striped">
                <thead>
                    <tr>
                        <th>Date</th>
                        <th>Customer</th>
                        <th>Phone</th>
                        <th>Items</th>
                        <th>Total Amount</th>
                    </tr>
                </thead>
                <tbody>
                    ${sales.map(sale => `
                        <tr>
                            <td>${new Date(sale.date).toLocaleDateString()}</td>
                            <td>${sale.customer_name}</td>
                            <td>${sale.customer_phone || '-'}</td>
                            <td>${sale.items.length}</td>
                            <td>₹${sale.total_amount.toFixed(2)}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
    `;
    
    document.getElementById('salesList').innerHTML = salesHtml;
}

function showNewSaleForm() {
    alert('New Sale form - To be implemented');
}

// Suppliers functions
async function loadSuppliers() {
    try {
        const response = await fetch(`${API_BASE}/suppliers`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const suppliers = await response.json();
            displaySuppliers(suppliers);
        }
    } catch (error) {
        console.error('Failed to load suppliers:', error);
    }
}

function displaySuppliers(suppliers) {
    if (suppliers.length === 0) {
        document.getElementById('suppliersList').innerHTML = '<p>No suppliers found</p>';
        return;
    }
    
    const suppliersHtml = `
        <div class="table-responsive">
            <table class="table table-striped">
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Contact Person</th>
                        <th>Phone</th>
                        <th>Email</th>
                        <th>Address</th>
                    </tr>
                </thead>
                <tbody>
                    ${suppliers.map(supplier => `
                        <tr>
                            <td>${supplier.name}</td>
                            <td>${supplier.contact_person}</td>
                            <td>${supplier.phone}</td>
                            <td>${supplier.email}</td>
                            <td>${supplier.address}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
    `;
    
    document.getElementById('suppliersList').innerHTML = suppliersHtml;
}

function showAddSupplierForm() {
    alert('Add Supplier form - To be implemented');
}