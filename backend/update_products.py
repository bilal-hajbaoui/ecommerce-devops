import mysql.connector, time

for i in range(15):
    try:
        conn = mysql.connector.connect(
            host='db', user='ecommerce', password='ecommerce_pass',
            database='ecommerce_db', port=3306
        )
        break
    except Exception as e:
        print(f"Retry {i+1}: {e}")
        time.sleep(2)

cur = conn.cursor()
cur.execute("DELETE FROM orders")
cur.execute("DELETE FROM products")
cur.execute("ALTER TABLE products AUTO_INCREMENT = 1")

products = [
    # iPhones (8)
    ("iPhone 15 Pro Max 256GB", 15999, 12),
    ("iPhone 15 Pro 128GB", 13999, 15),
    ("iPhone 15 Plus 256GB", 12999, 10),
    ("iPhone 15 128GB", 10999, 25),
    ("iPhone 14 Pro Max 256GB", 12499, 8),
    ("iPhone 14 Pro 128GB", 10499, 12),
    ("iPhone 14 128GB", 8499, 20),
    ("iPhone 13 128GB", 6999, 30),
    # iPads (7)
    ("iPad Pro 12.9 M2 256GB", 14999, 6),
    ("iPad Pro 11 M2 128GB", 10999, 9),
    ("iPad Air 5 64GB", 7499, 14),
    ("iPad Air 4 64GB", 5999, 18),
    ("iPad 10e Gen 64GB", 4499, 25),
    ("iPad 9e Gen 64GB", 3499, 30),
    ("iPad Mini 6 64GB", 6499, 12),
    # AirPods (7)
    ("AirPods Pro 2 USB-C", 2799, 40),
    ("AirPods Pro 2 Lightning", 2599, 35),
    ("AirPods 3", 1999, 50),
    ("AirPods 2", 1499, 60),
    ("AirPods Max", 6499, 8),
    ("AirPods Max USB-C", 6799, 6),
    ("Beats Studio Pro", 3299, 15),
    # MacBooks (8)
    ("MacBook Pro 16 M3 Max", 34999, 4),
    ("MacBook Pro 14 M3 Pro", 22999, 7),
    ("MacBook Pro 14 M3", 17999, 10),
    ("MacBook Air 15 M3", 14999, 12),
    ("MacBook Air 13 M2", 11999, 16),
    ("MacBook Air 13 M1", 8999, 22),
    ("MacBook Pro 13 M2", 13999, 9),
    ("MacBook Pro 16 M2 Pro", 27999, 5),
]

cur.executemany("INSERT INTO products (name, price, stock) VALUES (%s,%s,%s)", products)
conn.commit()
cur.close()
conn.close()
print(f"✅ {len(products)} produits Apple ajoutés avec succès!")
