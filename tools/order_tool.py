
import sqlite3


DB_NAME = "orders.db"


# Create database and table
def create_database():

    connection = sqlite3.connect(DB_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            product TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    # Insert sample orders
    sample_orders = [
        ("O1001", "C101", "iPhone 16", "Shipped"),
        ("O1002", "C102", "Samsung TV", "Processing"),
        ("O1003", "C103", "Laptop", "Delivered"),
        ("O1004", "C101", "Headphones", "Pending"),
        ("O1005", "C102", "Smart Watch", "Cancelled")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO orders
        (order_id, customer_id, product, status)
        VALUES (?, ?, ?, ?)
    """, sample_orders)

    connection.commit()
    connection.close()


# Get order status
def get_order_status(order_id):

    connection = sqlite3.connect(DB_NAME)

    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("""
        SELECT order_id, customer_id, product, status
        FROM orders
        WHERE order_id = ?
    """, (order_id,))

    order = cursor.fetchone()

    connection.close()

    if order is None:
        return {
            "success": False,
            "data": None,
            "error": "Order not found"
        }

    return {
        "success": True,
        "data": dict(order)
    }


# Test
if __name__ == "__main__":

    create_database()

    print(get_order_status("O1001"))

    print(get_order_status("O9999"))
