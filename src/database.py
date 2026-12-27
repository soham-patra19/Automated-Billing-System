
"""
Automated Billing System
Database Management Module

Uses SQLite to store products, customers, bills and bill items.
"""

import sqlite3
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database directory and file
DATABASE_DIR = BASE_DIR / "database"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATABASE_DIR / "billing.db"


def get_connection():
    """Create and return a database connection."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    """Create all required database tables."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Products table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                price REAL NOT NULL CHECK(price >= 0),
                stock INTEGER NOT NULL DEFAULT 0 CHECK(stock >= 0),
                gst_rate REAL NOT NULL DEFAULT 0 CHECK(gst_rate >= 0)
            )
        """)

        # Customers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                phone TEXT,
                email TEXT,
                address TEXT
            )
        """)

        # Bills table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bills (
                bill_id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_number TEXT NOT NULL UNIQUE,
                customer_id INTEGER,
                bill_date TEXT NOT NULL,
                subtotal REAL NOT NULL,
                discount REAL NOT NULL DEFAULT 0,
                tax_amount REAL NOT NULL DEFAULT 0,
                grand_total REAL NOT NULL,
                FOREIGN KEY (customer_id)
                    REFERENCES customers(customer_id)
                    ON DELETE SET NULL
            )
        """)

        # Bill items table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bill_items (
                item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                bill_id INTEGER NOT NULL,
                product_id INTEGER,
                product_name TEXT NOT NULL,
                quantity INTEGER NOT NULL CHECK(quantity > 0),
                unit_price REAL NOT NULL,
                gst_rate REAL NOT NULL DEFAULT 0,
                tax_amount REAL NOT NULL DEFAULT 0,
                total REAL NOT NULL,
                FOREIGN KEY (bill_id)
                    REFERENCES bills(bill_id)
                    ON DELETE CASCADE,
                FOREIGN KEY (product_id)
                    REFERENCES products(product_id)
                    ON DELETE SET NULL
            )
        """)

        connection.commit()
        print("Database initialized successfully!")

    except sqlite3.Error as error:
        connection.rollback()
        print(f"Database initialization error: {error}")
        raise

    finally:
        connection.close()


def execute_query(query, parameters=()):
    """Execute an INSERT, UPDATE or DELETE query."""
    connection = get_connection()

    try:
        cursor = connection.execute(query, parameters)
        connection.commit()
        return cursor.lastrowid

    except sqlite3.Error:
        connection.rollback()
        raise

    finally:
        connection.close()


def fetch_all(query, parameters=()):
    """Fetch multiple database records."""
    connection = get_connection()

    try:
        cursor = connection.execute(query, parameters)
        return cursor.fetchall()

    finally:
        connection.close()


def fetch_one(query, parameters=()):
    """Fetch a single database record."""
    connection = get_connection()

    try:
        cursor = connection.execute(query, parameters)
        return cursor.fetchone()

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()

    print(f"Database location: {DB_PATH}")

