from __future__ import annotations

import bcrypt

from database.db import db


def create_tables() -> None:
    cursor = db.cursor()

    cursor.execute(
        """
        IF OBJECT_ID('users', 'U') IS NULL
        BEGIN
            CREATE TABLE users (
                id INT IDENTITY(1,1) PRIMARY KEY,
                username NVARCHAR(50) UNIQUE NOT NULL,
                password_hash NVARCHAR(255) NOT NULL,
                role NVARCHAR(20) NOT NULL DEFAULT 'cashier'
            );
        END
        """
    )

    cursor.execute(
        """
        IF OBJECT_ID('products', 'U') IS NULL
        BEGIN
            CREATE TABLE products (
                id INT IDENTITY(1,1) PRIMARY KEY,
                name NVARCHAR(100) NOT NULL,
                price DECIMAL(10,2) NOT NULL,
                stock INT NOT NULL DEFAULT 0,
                barcode NVARCHAR(50) NULL
            );
        END
        """
    )

    cursor.execute(
        """
        IF OBJECT_ID('customers', 'U') IS NULL
        BEGIN
            CREATE TABLE customers (
                id INT IDENTITY(1,1) PRIMARY KEY,
                name NVARCHAR(100) NOT NULL,
                phone NVARCHAR(30) NULL,
                email NVARCHAR(100) NULL,
                address NVARCHAR(255) NULL
            );
        END
        """
    )

    cursor.execute(
        """
        IF OBJECT_ID('sales', 'U') IS NULL
        BEGIN
            CREATE TABLE sales (
                id INT IDENTITY(1,1) PRIMARY KEY,
                total DECIMAL(10,2) NOT NULL,
                sale_date DATETIME NOT NULL DEFAULT GETDATE(),
                cashier_id INT NOT NULL,
                customer_id INT NULL,
                CONSTRAINT FK_sales_users
                    FOREIGN KEY (cashier_id) REFERENCES users(id)
            );
        END
        """
    )

    cursor.execute(
        """
        IF COL_LENGTH('sales', 'customer_id') IS NULL
        BEGIN
            ALTER TABLE sales ADD customer_id INT NULL;
        END
        """
    )

    cursor.execute(
        """
        IF NOT EXISTS (
            SELECT 1
            FROM sys.foreign_keys
            WHERE name = 'FK_sales_customers'
        )
        BEGIN
            ALTER TABLE sales WITH CHECK
            ADD CONSTRAINT FK_sales_customers
            FOREIGN KEY (customer_id) REFERENCES customers(id);
        END
        """
    )

    cursor.execute(
        """
        IF OBJECT_ID('sale_items', 'U') IS NULL
        BEGIN
            CREATE TABLE sale_items (
                id INT IDENTITY(1,1) PRIMARY KEY,
                sale_id INT NOT NULL,
                product_id INT NOT NULL,
                quantity INT NOT NULL,
                unit_price DECIMAL(10,2) NOT NULL,
                CONSTRAINT FK_sale_items_sales
                    FOREIGN KEY (sale_id) REFERENCES sales(id),
                CONSTRAINT FK_sale_items_products
                    FOREIGN KEY (product_id) REFERENCES products(id)
            );
        END
        """
    )

    cursor.execute(
        """
        IF OBJECT_ID('suppliers', 'U') IS NULL
        BEGIN
            CREATE TABLE suppliers (
                id INT IDENTITY(1,1) PRIMARY KEY,
                name NVARCHAR(100) NOT NULL,
                phone NVARCHAR(30) NULL,
                email NVARCHAR(100) NULL,
                company NVARCHAR(100) NULL,
                address NVARCHAR(255) NULL
            );
        END
        """
    )

    db.commit()


def seed_data() -> None:
    cursor = db.cursor()

    cursor.execute("SELECT COUNT(1) FROM users")
    users_count = cursor.fetchone()[0]

    if users_count == 0:
        admin_hash = bcrypt.hashpw("admin123".encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        cursor.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ("admin", admin_hash, "admin"),
        )

    cursor.execute("SELECT COUNT(1) FROM products")
    products_count = cursor.fetchone()[0]

    if products_count == 0:
        sample_products = [
            ("Coffee", 2.50, 100, "1110001"),
            ("Espresso", 3.00, 100, "1110002"),
            ("Latte", 3.75, 100, "1110003"),
            ("Cappuccino", 3.80, 100, "1110004"),
            ("Mocha", 4.10, 100, "1110005"),
        ]
        cursor.executemany(
            "INSERT INTO products (name, price, stock, barcode) VALUES (?, ?, ?, ?)",
            sample_products,
        )

    db.commit()
