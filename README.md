# 🏪 Kirana Store — Inventory Management System

A full-stack web application for managing a small Indian Kirana (grocery) store's inventory, purchases, sales, customers, and suppliers.

## Tech Stack
- **Frontend**: HTML5, CSS3 (Vanilla), JavaScript
- **Backend**: Python FastAPI
- **Database**: MySQL 8.0

## Setup Instructions

### 1. Database Setup
1. Make sure MySQL 8.0 is installed and running
2. Open MySQL Workbench or terminal and run:
```sql
source database/schema.sql
```
This creates the `kirana_store` database with all tables, sample data, stored procedures, and views.

### 2. Backend Setup
```bash
cd backend

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Configure database connection
# Edit .env file with your MySQL credentials
notepad .env

# Run the server
python main.py
```
The API will be available at **http://localhost:8000**
- Swagger docs: http://localhost:8000/docs

### 3. Frontend
The frontend is served automatically by FastAPI at http://localhost:8000
Just open your browser and go to **http://localhost:8000**

## Features
- 📦 **Products**: Hierarchical categories, brands, variants (size/price/stock)
- 🚚 **Purchases**: Create POs, auto-create batches, update stock
- 🧾 **Sales**: POS-style invoicing, FIFO stock deduction, credit management
- 👤 **Customers**: Credit limits, outstanding balance, ledger view
- 🤝 **Suppliers**: GSTIN, payment terms, purchase history
- 📊 **Reports**: Stock valuation, expiry alerts, price comparison
- 💰 **Sasta Saman**: Track which items got cheaper/expensive across purchases
- 🌳 **Settings**: Expandable category & brand tree management

## API Endpoints
| Resource | Endpoints |
|----------|-----------|
| Categories | GET/POST/PUT/DELETE `/api/categories/`, GET `/api/categories/tree` |
| Brands | GET/POST/PUT/DELETE `/api/brands/`, GET `/api/brands/tree` |
| Products | GET/POST/PUT/DELETE `/api/products/` (search & filter) |
| Variants | GET/POST/PUT/DELETE `/api/variants/` |
| Batches | GET/POST/PUT/DELETE `/api/batches/` |
| Purchases | GET/POST `/api/purchases/` |
| Sales | GET/POST `/api/sales/` |
| Customers | GET/POST/PUT/DELETE `/api/customers/`, GET `/api/customers/outstanding` |
| Suppliers | GET/POST/PUT/DELETE `/api/suppliers/` |
| Payments | GET/POST `/api/payments/` |
| Dashboard | GET `/api/dashboard/stats,top-products,low-stock,expiry-alerts,price-comparison,stock-summary` |
| Inventory | GET `/api/inventory/`, POST `/api/inventory/adjustment` |
