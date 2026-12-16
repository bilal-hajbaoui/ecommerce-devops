from flask import Flask, jsonify, request
from flask_cors import CORS
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
import mysql.connector
import os
import time

app = Flask(__name__)
CORS(app)

REQUEST_COUNT = Counter('ecommerce_requests_total', 'Total requests')
ORDERS_COUNT = Counter('ecommerce_orders_total', 'Total orders')

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'db'),
    'user': os.getenv('DB_USER', 'ecommerce'),
    'password': os.getenv('DB_PASSWORD', 'ecommerce_pass'),
    'database': os.getenv('DB_NAME', 'ecommerce_db'),
    'port': int(os.getenv('DB_PORT', 3306)),
}

def get_db():
    for i in range(15):
        try:
            return mysql.connector.connect(**DB_CONFIG)
        except Exception as e:
            print(f"DB not ready ({i+1}/15): {e}", flush=True)
            time.sleep(2)
    raise RuntimeError("DB connection failed")

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            price DECIMAL(10,2) NOT NULL,
            stock INT DEFAULT 0
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INT AUTO_INCREMENT PRIMARY KEY,
            product_id INT,
            quantity INT,
            total DECIMAL(10,2),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("SELECT COUNT(*) FROM products")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO products (name, price, stock) VALUES (%s, %s, %s)",
            [
                ("Laptop Dell", 7500.00, 10),
                ("Souris Logitech", 150.00, 50),
                ("Clavier Mech", 450.00, 25),
                ("Casque Sony", 1200.00, 15),
            ],
        )
    conn.commit()
    cur.close()
    conn.close()

@app.route('/')
def home():
    REQUEST_COUNT.inc()
    return jsonify({"service": "ecommerce-backend", "version": "1.0"})

@app.route('/health')
def health():
    try:
        conn = get_db()
        conn.close()
        return jsonify({"status": "healthy", "db": "connected"}), 200
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 500

@app.route('/api/products')
def products():
    REQUEST_COUNT.inc()
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM products")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows)

@app.route('/api/orders', methods=['POST'])
def create_order():
    REQUEST_COUNT.inc()
    data = request.get_json()
    product_id = data.get('product_id')
    quantity = int(data.get('quantity', 1))
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT price, stock FROM products WHERE id=%s", (product_id,))
    p = cur.fetchone()
    if not p:
        cur.close(); conn.close()
        return jsonify({"error": "Product not found"}), 404
    if p['stock'] < quantity:
        cur.close(); conn.close()
        return jsonify({"error": "Not enough stock"}), 400
    total = float(p['price']) * quantity
    cur.execute("INSERT INTO orders (product_id, quantity, total) VALUES (%s,%s,%s)",
                (product_id, quantity, total))
    cur.execute("UPDATE products SET stock = stock - %s WHERE id=%s", (quantity, product_id))
    conn.commit()
    order_id = cur.lastrowid
    cur.close(); conn.close()
    ORDERS_COUNT.inc()
    return jsonify({"order_id": order_id, "total": total}), 201

@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000)
