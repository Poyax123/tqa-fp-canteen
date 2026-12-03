"""Create the database and load fake test data.

Usage:
    python seed.py                 normal data (10 menu items, 1 staff user, 5 orders)
    python seed.py --perf          performance data (50 menu items, 500 orders on 2026-12-02)
    python seed.py --db other.db   write to another file
Running it again deletes the old data and starts fresh.
"""
import argparse
import os
import random
from werkzeug.security import generate_password_hash
import db

STAFF_USER = "staff01"
STAFF_PASSWORD = "Canteen123"

MENU = [  # item_id, name, price_cents, stock
    (1, "Chicken Adobo", 5500, 12), (2, "Pancit Canton", 4000, 5), (3, "Fried Egg", 1500, 0),
    (4, "Iced Tea", 2000, 30), (5, "Burger Steak", 6500, 8), (6, "Spaghetti", 4500, 15),
    (7, "Siomai (4 pcs)", 3000, 20), (8, "Hotdog Sandwich", 2500, 18), (9, "Mineral Water", 1500, 40),
    (10, "Banana Cue", 1200, 25),
]
ORDERS = [  # order_id, student, status, total_cents, created_at, claimed_at, [(item_id, qty, unit_price)]
    (99, "Maria Santos", "claimed", 4000, "2026-12-02 09:30:00", "2026-12-02 09:50:00", [(2, 1, 4000)]),
    (100, "Ana Reyes", "claimed", 13000, "2026-12-02 11:05:00", "2026-12-02 11:25:00", [(1, 2, 5500), (4, 1, 2000)]),
    (101, "Pedro Cruz", "pending", 5500, "2026-12-02 12:10:00", None, [(1, 1, 5500)]),
    (102, "Liza Gomez", "ready", 4000, "2026-12-03 07:45:00", None, [(2, 1, 4000)]),
    (103, "Mark Tan", "pending", 2000, "2026-12-03 07:50:00", None, [(4, 1, 2000)]),
]


def seed(path, perf=False):
    if os.path.exists(path):
        os.remove(path)
    conn = db.connect(path)
    db.init_schema(conn)
    conn.execute("BEGIN")
    conn.execute("INSERT INTO staff_users(username, password_hash) VALUES (?, ?)",
                 (STAFF_USER, generate_password_hash(STAFF_PASSWORD)))
    conn.executemany("INSERT INTO menu_items(item_id, name, price_cents, stock) VALUES (?,?,?,?)", MENU)
    if perf:
        for i in range(11, 51):
            conn.execute("INSERT INTO menu_items(item_id, name, price_cents, stock) VALUES (?,?,?,?)",
                         (i, f"Sample Item {i}", 1000 + i * 10, 100))
        random.seed(1)
        for n in range(500):
            oid = 1000 + n
            item = random.randint(1, 50)
            price = conn.execute("SELECT price_cents FROM menu_items WHERE item_id=?", (item,)).fetchone()[0]
            qty = random.randint(1, 3)
            status = random.choice(["pending", "ready", "claimed"])
            conn.execute("INSERT INTO orders(order_id, student_name, status, total_cents, created_at, claimed_at) VALUES (?,?,?,?,?,?)",
                         (oid, f"Student {n}", status, price * qty, "2026-12-02 10:00:00",
                          "2026-12-02 10:20:00" if status == "claimed" else None))
            conn.execute("INSERT INTO order_items(order_id, item_id, quantity, unit_price_cents) VALUES (?,?,?,?)",
                         (oid, item, qty, price))
    else:
        for oid, student, status, total, created, claimed, lines in ORDERS:
            conn.execute("INSERT INTO orders(order_id, student_name, status, total_cents, created_at, claimed_at) VALUES (?,?,?,?,?,?)",
                         (oid, student, status, total, created, claimed))
            for item, qty, price in lines:
                conn.execute("INSERT INTO order_items(order_id, item_id, quantity, unit_price_cents) VALUES (?,?,?,?)",
                             (oid, item, qty, price))
    conn.execute("COMMIT")
    n_menu = conn.execute("SELECT COUNT(*) FROM menu_items").fetchone()[0]
    n_orders = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    conn.close()
    return n_menu, n_orders


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--perf", action="store_true")
    ap.add_argument("--db", default=None)
    a = ap.parse_args()
    path = a.db or db.db_path()
    m, o = seed(path, a.perf)
    print(f"Database ready: {path}\n  menu items: {m}\n  orders: {o}\n  staff login: {STAFF_USER} / {STAFF_PASSWORD}")
