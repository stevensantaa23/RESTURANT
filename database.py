import sqlite3

DATABASE_NAME = "restaurant.db"


def connect_to_database():
    connection = sqlite3.connect(DATABASE_NAME)
    return connection


def create_tables():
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

    connection.commit()
    connection.close()


def add_product(name, category, price, quantity):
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
    connection = connect_to_database()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM products ORDER BY id DESC")
    products = cursor.fetchall()

    connection.close()
    return products


def update_product(product_id, name, category, price, quantity):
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
    connection = connect_to_database()
    cursor = connection.cursor()

    cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))

    connection.commit()
    connection.close()


def search_products(search_text):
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


if __name__ == "__main__":
    create_tables()
    print("Database is ready!")
