import json
import os
from datetime import datetime, timedelta

# Create data directory if it doesn't exist
if not os.path.exists('data'):
    os.makedirs('data')

# Create demo purchase data
purchases = [
    {
        "id": 1,
        "supplier_id": 1,
        "medicine_id": 1,
        "quantity": 100,
        "purchase_price": 8.50,
        "total_cost": 850.00,
        "date": "2024-01-15",
        "invoice_number": "INV-001",
        "created_at": datetime.now().isoformat(),
        "created_by": 1
    },
    {
        "id": 2,
        "supplier_id": 2,
        "medicine_id": 2,
        "quantity": 50,
        "purchase_price": 45.00,
        "total_cost": 2250.00,
        "date": "2024-01-20",
        "invoice_number": "INV-002",
        "created_at": datetime.now().isoformat(),
        "created_by": 1
    },
    {
        "id": 3,
        "supplier_id": 1,
        "medicine_id": 3,
        "quantity": 75,
        "purchase_price": 12.00,
        "total_cost": 900.00,
        "date": "2024-02-01",
        "invoice_number": "INV-003",
        "created_at": datetime.now().isoformat(),
        "created_by": 1
    },
    {
        "id": 4,
        "supplier_id": 3,
        "medicine_id": 4,
        "quantity": 200,
        "purchase_price": 3.50,
        "total_cost": 700.00,
        "date": "2024-02-10",
        "invoice_number": "INV-004",
        "created_at": datetime.now().isoformat(),
        "created_by": 1
    },
    {
        "id": 5,
        "supplier_id": 2,
        "medicine_id": 5,
        "quantity": 30,
        "purchase_price": 85.00,
        "total_cost": 2550.00,
        "date": "2024-02-15",
        "invoice_number": "INV-005",
        "created_at": datetime.now().isoformat(),
        "created_by": 1
    }
]

# Save purchase data
with open('data/purchases.json', 'w') as f:
    json.dump(purchases, f, indent=2)

print("Demo purchase data created successfully!")
print("Purchase records:", len(purchases))
print("Total investment: Rs.", sum(p['total_cost'] for p in purchases))