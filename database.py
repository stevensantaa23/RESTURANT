"""SQLite database layer for products, orders, order items, and dashboard stats."""

import sqlite3
from datetime import datetime

DATABASE_NAME = "restaurant.db"


def connect_to_database():
    """Create and return a connection to the SQLite database."""
    return sqlite3.connect(DATABASE_NAME)


def create_tables():
    """Initialize required tables if they do not exist."""
    connection = connect_to_database()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            subtotal REAL NOT NULL,
            tax REAL NOT NULL,
            total REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER,
            product_name TEXT NOT NULL,
            unit_price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            line_total REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id) ON DELETE CASCADE
        )
    """)

    connection.commit()
    connection.close()


def add_product(name, category, price, quantity):
    """Insert a new product into the products table."""
    connection = connect_to_database()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO products (name, category, price, quantity)
        VALUES (?, ?, ?, ?)
        """,
        (name, category, price, quantity),
    )

    connection.commit()
    connection.close()


def get_all_products():
    """Fetch all products ordered by newest ID first."""
    connection = connect_to_database()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM products ORDER BY id DESC")
    products = cursor.fetchall()

    connection.close()
    return products


def update_product(product_id, name, category, price, quantity):
    """Update an existing product by ID."""
    connection = connect_to_database()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE products
        SET name = ?, category = ?, price = ?, quantity = ?
        WHERE id = ?
        """,
        (name, category, price, quantity, product_id),
    )

    connection.commit()
    connection.close()


def delete_product(product_id):
    """Delete a product by ID."""
    connection = connect_to_database()
    cursor = connection.cursor()

    cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))

    connection.commit()
    connection.close()


def search_products(search_text):
    """Search products by name or category."""
    connection = connect_to_database()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT * FROM products
        WHERE name LIKE ? OR category LIKE ?
        ORDER BY id DESC
        """,
        (f"%{search_text}%", f"%{search_text}%"),
    )

    products = cursor.fetchall()

    connection.close()
    return products


def create_order_record(customer_name, subtotal, tax, total, items):
    """Save an order, insert its line items, and deduct stock atomically."""
    connection = connect_to_database()
    cursor = connection.cursor()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    try:
        cursor.execute(
            """
            INSERT INTO orders (customer_name, subtotal, tax, total, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (customer_name, subtotal, tax, total, created_at),
        )
        order_id = cursor.lastrowid

        for item in items:
            cursor.execute(
                """
                INSERT INTO order_items (order_id, product_id, product_name, unit_price, quantity, line_total)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    item["product_id"],
                    item["name"],
                    item["price"],
                    item["quantity"],
                    item["line_total"],
                ),
            )
            cursor.execute(
                """
                UPDATE products
                SET quantity = quantity - ?
                WHERE id = ? AND quantity >= ?
                """,
                (item["quantity"], item["product_id"], item["quantity"]),
            )
            if cursor.rowcount == 0:
                raise ValueError(f"الكمية المتاحة غير كافية للصنف: {item['name']}")

        connection.commit()
        return order_id
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def get_all_orders():
    """Fetch all orders ordered by newest ID first."""
    connection = connect_to_database()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, customer_name, subtotal, tax, total, created_at
        FROM orders
        ORDER BY id DESC
        """)
    orders = cursor.fetchall()

    connection.close()
    return orders


def get_order_items(order_id):
    """Fetch all items belonging to a specific order ID."""
    connection = connect_to_database()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT product_name, unit_price, quantity, line_total
        FROM order_items
        WHERE order_id = ?
        """,
        (order_id,),
    )
    rows = cursor.fetchall()

    connection.close()
    return rows


def get_dashboard_summary():
    """Return summary metrics and recent orders for the dashboard."""
    connection = connect_to_database()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*), COALESCE(SUM(total), 0.0) FROM orders")
    total_orders, total_sales = cursor.fetchone()

    cursor.execute("SELECT COUNT(*) FROM products")
    products_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(DISTINCT LOWER(TRIM(customer_name)))
        FROM orders
        WHERE TRIM(customer_name) != '' AND LOWER(TRIM(customer_name)) != 'walk-in'
        """)
    customers_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT id, customer_name, total, created_at
        FROM orders
        ORDER BY id DESC
        LIMIT 5
        """)
    recent_orders = cursor.fetchall()

    connection.close()
    return {
        "total_orders": total_orders,
        "total_sales": float(total_sales),
        "products_count": products_count,
        "customers_count": customers_count,
        "recent_orders": recent_orders,
    }


if __name__ == "__main__":
    create_tables()
    print("Database is ready!")
