CREATE TABLE IF NOT EXISTS menu_items (
    item_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL UNIQUE COLLATE NOCASE CHECK (length(name) BETWEEN 1 AND 50),
    price_cents INTEGER NOT NULL CHECK (price_cents > 0 AND price_cents <= 999999),
    stock       INTEGER NOT NULL CHECK (stock BETWEEN 0 AND 999)
);
CREATE TABLE IF NOT EXISTS orders (
    order_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT NOT NULL CHECK (length(student_name) BETWEEN 1 AND 50),
    status       TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','ready','claimed')),
    total_cents  INTEGER NOT NULL CHECK (total_cents >= 0),
    created_at   TEXT NOT NULL,
    claimed_at   TEXT
);
CREATE TABLE IF NOT EXISTS order_items (
    order_item_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id         INTEGER NOT NULL REFERENCES orders(order_id),
    item_id          INTEGER NOT NULL REFERENCES menu_items(item_id),
    quantity         INTEGER NOT NULL CHECK (quantity BETWEEN 1 AND 20),
    unit_price_cents INTEGER NOT NULL CHECK (unit_price_cents > 0)
);
CREATE TABLE IF NOT EXISTS staff_users (
    staff_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);
