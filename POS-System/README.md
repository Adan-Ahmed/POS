# POS System (Python + Tkinter + SQL Server)

A modular, real-world ready Point of Sale (POS) desktop application built with:

- **Python 3**
- **Tkinter** for GUI
- **SQL Server** for database
- **pyodbc** for connectivity
- **bcrypt** for secure password hashing

## Features

- User login with hashed password verification
- Dashboard with Sales, Inventory, Customers, and Suppliers modules
- Sales workflow with cart, tax calculation, customer capture, checkout, receipt generation, and stock deduction
- Inventory management (add product, update stock, delete product)
- Customer management (add, update, delete, refresh)
- Supplier management (add, update, delete, refresh)
- Daily sales reporting service

## Project Structure

```text
POS-System/
├── main.py
├── database/
│   ├── db.py
│   └── schema.py
├── ui/
│   ├── login.py
│   ├── dashboard.py
│   ├── sales.py
│   ├── inventory.py
│   ├── customers.py
│   └── supplier.py
├── models/
│   ├── product.py
│   ├── sale.py
│   └── user.py
├── services/
│   ├── billing.py
│   ├── report.py
│   └── auth.py
├── assets/
└── README.md
```

## Setup

1. **Install prerequisites**
   - Python 3.10+ recommended
   - SQL Server (with `SQLEXPRESS` instance)
   - ODBC Driver 17 for SQL Server

2. **Create database**
   - Create a SQL Server database named `POS_DB`.

3. **Install Python packages**

   ```bash
   pip install pyodbc bcrypt
   ```

4. **Update DB connection settings**
   - Open `database/db.py` or set environment variables before launching the app.
   - Recommended for Windows auth:
     - `set POS_SQL_SERVER=DESKTOP-LK7C1B6\SQLEXPRESS`
     - `set POS_SQL_TRUSTED_CONNECTION=true`
   - For SQL authentication:
     - `set POS_SQL_UID=sa`
     - `set POS_SQL_PWD=your_password`
     - `set POS_SQL_TRUSTED_CONNECTION=false`

## Run

From inside `POS-System`:

```bash
python main.py
```

## Default Login

- **Username:** `admin`
- **Password:** `admin123`

The default admin account is seeded automatically on first run if the users table is empty.
