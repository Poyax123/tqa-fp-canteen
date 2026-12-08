import os
from datetime import datetime
from functools import wraps

from flask import (Flask, g, jsonify, redirect, render_template, request, session, url_for, flash)
from werkzeug.security import check_password_hash

import db
import logic

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")
app.jinja_env.filters["money"] = logic.format_money

login_throttle = logic.LoginThrottle()


def throttle_key(username):
    return (request.remote_addr, str(username).strip().lower())


def locked_message(seconds):
    return f"Too many failed attempts. Try again in {seconds} seconds."


INVALID_STATUS_MSG = "Invalid status change. An order must go pending > ready > claimed."


def ensure_db():
    if not os.path.exists(db.db_path()):
        import seed
        seed.seed(db.db_path())


ensure_db()


def get_db():
    if "db" not in g:
        g.db = db.connect()
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


# ------------------------------------------------------------------ shared services
def place_order(conn, student_name, wanted):
    """wanted: {item_id: quantity}. Returns (order_id, error) where error is {'message':..., 'item':...}."""
    if not wanted:
        return None, {"message": "Your cart is empty"}
    name, err = logic.validate_name(student_name)
    if err:
        return None, {"message": err}
    conn.execute("BEGIN IMMEDIATE")
    try:
        lines, total = [], 0
        for item_id, qty in wanted.items():
            row = conn.execute("SELECT * FROM menu_items WHERE item_id = ?", (item_id,)).fetchone()
            if row is None:
                conn.execute("ROLLBACK")
                return None, {"message": f"Item {item_id} not found"}
            msg = logic.stock_error(row["stock"], 0, qty)
            if msg:
                conn.execute("ROLLBACK")
                return None, {"message": msg, "item": row["name"]}
            lines.append((row, qty))
            total += row["price_cents"] * qty
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cur = conn.execute("INSERT INTO orders(student_name, status, total_cents, created_at) VALUES (?,?,?,?)",
                           (name, "pending", total, now))
        order_id = cur.lastrowid
        for row, qty in lines:
            conn.execute("INSERT INTO order_items(order_id, item_id, quantity, unit_price_cents) VALUES (?,?,?,?)",
                         (order_id, row["item_id"], qty, row["price_cents"]))
            conn.execute("UPDATE menu_items SET stock = stock - ? WHERE item_id = ?", (qty, row["item_id"]))
        conn.execute("COMMIT")
        return order_id, None
    except Exception:
        conn.execute("ROLLBACK")
        raise


def change_status(conn, order_id, new_status):
    """Returns (ok, message, http_code)."""
    row = conn.execute("SELECT status FROM orders WHERE order_id = ?", (order_id,)).fetchone()
    if row is None:
        return False, "Order not found", 404
    if new_status not in logic.STATUSES:
        return False, "Status must be pending, ready, or claimed.", 400
    if not logic.can_transition(row["status"], new_status):
        return False, INVALID_STATUS_MSG, 400
    claimed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S") if new_status == "claimed" else None
    conn.execute("UPDATE orders SET status = ?, claimed_at = ? WHERE order_id = ?", (new_status, claimed_at, order_id))
    return True, None, 200


def sales_summary(conn, date_str):
    rows = conn.execute("SELECT status, total_cents FROM orders WHERE substr(created_at, 1, 10) = ?", (date_str,)).fetchall()
    claimed = [r for r in rows if r["status"] == "claimed"]
    return {"date": date_str, "orders": len(rows), "claimed": len(claimed),
            "total_cents": sum(r["total_cents"] for r in claimed)}


def order_with_items(conn, order_id):
    o = conn.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone()
    if o is None:
        return None
    items = conn.execute("""SELECT m.name, oi.quantity, oi.unit_price_cents FROM order_items oi
                            JOIN menu_items m ON m.item_id = oi.item_id WHERE oi.order_id = ?""", (order_id,)).fetchall()
    return o, items


# ------------------------------------------------------------------ cart helpers (web)
def get_cart():
    return {int(k): v for k, v in session.get("cart", {}).items()}


def save_cart(cart):
    session["cart"] = {str(k): v for k, v in cart.items()}


def cart_details(conn, cart):
    lines = []
    for item_id, qty in cart.items():
        row = conn.execute("SELECT * FROM menu_items WHERE item_id = ?", (item_id,)).fetchone()
        if row:
            lines.append({"item": row, "qty": qty, "line_cents": row["price_cents"] * qty})
    total = logic.cart_total((l["item"]["price_cents"], l["qty"]) for l in lines)
    return lines, total


# ------------------------------------------------------------------ student pages
@app.route("/")
def index():
    conn = get_db()
    items = conn.execute("SELECT * FROM menu_items ORDER BY item_id").fetchall()
    lines, total = cart_details(conn, get_cart())
    track = None
    order_no = request.args.get("order_no")
    if order_no is not None:
        order_id = logic.parse_id(order_no)
        row = None
        if order_id is not None:
            row = conn.execute("SELECT status FROM orders WHERE order_id = ?", (order_id,)).fetchone()
        track = {"status": row["status"]} if row else {"error": "Order not found"}
    return render_template("index.html", items=items, lines=lines, total=total, track=track,
                           order_no=order_no or "", placed=session.pop("placed_order", None))


@app.post("/cart/add")
def cart_add():
    conn = get_db()
    qty, err = logic.parse_quantity(request.form.get("quantity", ""))
    if err:
        flash(err, "error")
        return redirect(url_for("index"))
    item_id = logic.parse_id(request.form.get("item_id"))
    item = conn.execute("SELECT * FROM menu_items WHERE item_id = ?", (item_id,)).fetchone() if item_id is not None else None
    if item is None:
        flash("Item not found", "error")
        return redirect(url_for("index"))
    cart = get_cart()
    in_cart = cart.get(item["item_id"], 0)
    msg = logic.stock_error(item["stock"], in_cart, qty)
    if msg:
        flash(msg, "error")
    elif in_cart + qty > logic.MAX_QTY:
        flash("You can order at most 20 of one item.", "error")
    else:
        cart[item["item_id"]] = in_cart + qty
        save_cart(cart)
        flash(f"Added {qty} x {item['name']} to the cart.", "success")
    return redirect(url_for("index"))


@app.post("/cart/update")
def cart_update():
    conn = get_db()
    qty, err = logic.parse_quantity(request.form.get("quantity", ""))
    item_id = logic.parse_id(request.form.get("item_id"))
    item = conn.execute("SELECT * FROM menu_items WHERE item_id = ?", (item_id,)).fetchone() if item_id is not None else None
    cart = get_cart()
    if err:
        flash(err, "error")
    elif item is None or item["item_id"] not in cart:
        flash("Item is not in the cart.", "error")
    else:
        msg = logic.stock_error(item["stock"], 0, qty)
        if msg:
            flash(msg, "error")
        else:
            cart[item["item_id"]] = qty
            save_cart(cart)
    return redirect(url_for("index"))


@app.post("/cart/remove")
def cart_remove():
    cart = get_cart()
    item_id = logic.parse_id(request.form.get("item_id"))
    if item_id is not None:
        cart.pop(item_id, None)
    save_cart(cart)
    return redirect(url_for("index"))


@app.post("/order")
def order_submit():
    conn = get_db()
    order_id, err = place_order(conn, request.form.get("student_name", ""), get_cart())
    if err:
        msg = f"{err['item']}: {err['message']}" if err.get("item") else err["message"]
        flash(msg, "error")
    else:
        save_cart({})
        session["placed_order"] = order_id
        flash("Order placed! Keep your order number to check the status.", "success")
    return redirect(url_for("index"))


# ------------------------------------------------------------------ staff pages
def staff_required(view):
    @wraps(view)
    def wrapper(*a, **kw):
        if not session.get("staff"):
            return redirect(url_for("staff_login"))
        return view(*a, **kw)
    return wrapper


@app.route("/staff/login", methods=["GET", "POST"])
def staff_login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        key = throttle_key(username)
        wait = login_throttle.seconds_locked(key)
        if wait:
            flash(locked_message(wait), "error")
            return render_template("staff_login.html")
        row = get_db().execute("SELECT * FROM staff_users WHERE username = ?", (username,)).fetchone()
        if row and check_password_hash(row["password_hash"], request.form.get("password", "")):
            login_throttle.reset(key)
            session["staff"] = row["username"]
            return redirect(url_for("staff_orders"))
        login_throttle.record_failure(key)
        flash("Invalid username or password.", "error")
    return render_template("staff_login.html")


@app.route("/staff/logout")
def staff_logout():
    session.pop("staff", None)
    return redirect(url_for("staff_login"))


@app.route("/staff/orders")
@staff_required
def staff_orders():
    conn = get_db()
    orders = conn.execute("""SELECT * FROM orders ORDER BY
        CASE status WHEN 'pending' THEN 0 WHEN 'ready' THEN 1 ELSE 2 END, order_id DESC""").fetchall()
    rows = []
    for o in orders:
        _, items = order_with_items(conn, o["order_id"])
        rows.append({"order": o, "items": ", ".join(f"{i['quantity']}x {i['name']}" for i in items)})
    return render_template("staff_orders.html", rows=rows)


@app.post("/staff/orders/<int:order_id>/status")
@staff_required
def staff_set_status(order_id):
    ok, msg, _code = change_status(get_db(), order_id, request.form.get("status", ""))
    if not ok:
        flash(msg, "error")
    return redirect(url_for("staff_orders"))


@app.route("/staff/menu")
@staff_required
def staff_menu():
    items = get_db().execute("SELECT * FROM menu_items ORDER BY item_id").fetchall()
    return render_template("staff_menu.html", items=items)


@app.post("/staff/menu/add")
@staff_required
def staff_menu_add():
    conn = get_db()
    name, e1 = logic.validate_name(request.form.get("name", ""))
    price, e2 = logic.parse_price(request.form.get("price", ""))
    stock, e3 = logic.parse_stock(request.form.get("stock", ""))
    err = e1 or e2 or e3
    if not err:
        taken = {logic.normalize_name(r["name"]) for r in conn.execute("SELECT name FROM menu_items")}
        if logic.normalize_name(name) in taken:
            err = "An item with this name already exists."
    if err:
        flash(err, "error")
    else:
        conn.execute("INSERT INTO menu_items(name, price_cents, stock) VALUES (?,?,?)", (name, price, stock))
        flash(f"Saved {name}.", "success")
    return redirect(url_for("staff_menu"))


@app.post("/staff/menu/<int:item_id>/edit")
@staff_required
def staff_menu_edit(item_id):
    conn = get_db()
    price, e2 = logic.parse_price(request.form.get("price", ""))
    stock, e3 = logic.parse_stock(request.form.get("stock", ""))
    err = e2 or e3
    if conn.execute("SELECT 1 FROM menu_items WHERE item_id = ?", (item_id,)).fetchone() is None:
        err = "Item not found"
    if err:
        flash(err, "error")
    else:
        conn.execute("UPDATE menu_items SET price_cents = ?, stock = ? WHERE item_id = ?", (price, stock, item_id))
        flash("Item updated.", "success")
    return redirect(url_for("staff_menu"))


@app.route("/staff/sales")
@staff_required
def staff_sales():
    conn = get_db()
    raw = request.args.get("date")
    summary, shown_date = None, session.get("last_sales_date") or datetime.now().strftime("%Y-%m-%d")
    if raw is None:
        raw = shown_date
    date_str, err = logic.parse_date(raw)
    if err:
        flash(err, "error")
    else:
        shown_date = date_str
        session["last_sales_date"] = date_str
    summary = sales_summary(conn, shown_date)
    return render_template("staff_sales.html", summary=summary, date_value=raw)


# ------------------------------------------------------------------ JSON API
def api_staff_required(view):
    @wraps(view)
    def wrapper(*a, **kw):
        if not session.get("staff"):
            return jsonify(error="Login required"), 401
        return view(*a, **kw)
    return wrapper


@app.post("/api/login")
def api_login():
    data = request.get_json(silent=True) or {}
    username = str(data.get("username", "")).strip()
    key = throttle_key(username)
    wait = login_throttle.seconds_locked(key)
    if wait:
        return jsonify(error=locked_message(wait)), 429
    row = get_db().execute("SELECT * FROM staff_users WHERE username = ?", (username,)).fetchone()
    if row and check_password_hash(row["password_hash"], str(data.get("password", ""))):
        login_throttle.reset(key)
        session["staff"] = row["username"]
        return jsonify(message="Logged in")
    login_throttle.record_failure(key)
    return jsonify(error="Invalid username or password."), 401


@app.get("/api/menu")
def api_menu():
    rows = get_db().execute("SELECT * FROM menu_items ORDER BY item_id").fetchall()
    return jsonify([{"item_id": r["item_id"], "name": r["name"], "price": r["price_cents"] / 100, "stock": r["stock"]}
                    for r in rows])


@app.post("/api/orders")
def api_create_order():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Request body must be JSON."), 400
    items = data.get("items")
    wanted = {}
    if isinstance(items, list):
        for it in items:
            if not isinstance(it, dict):
                return jsonify(error="Each item must have item_id and quantity."), 400
            qty, err = logic.parse_quantity(it.get("quantity"))
            if err:
                return jsonify(error=err), 400
            try:
                item_id = int(it.get("item_id"))
            except (TypeError, ValueError):
                return jsonify(error="item_id must be a number."), 400
            wanted[item_id] = wanted.get(item_id, 0) + qty
    order_id, err = place_order(get_db(), data.get("student_name", ""), wanted)
    if err:
        return jsonify(error=err["message"], **({"item": err["item"]} if err.get("item") else {})), 400
    o, _ = order_with_items(get_db(), order_id)
    return jsonify(order_id=order_id, status=o["status"], total=o["total_cents"] / 100), 201


@app.get("/api/orders/<int:order_id>")
def api_get_order(order_id):
    found = order_with_items(get_db(), order_id)
    if found is None:
        return jsonify(error="Order not found"), 404
    o, items = found
    return jsonify(order_id=o["order_id"], status=o["status"], total=o["total_cents"] / 100,
                   items=[{"name": i["name"], "quantity": i["quantity"]} for i in items])


@app.patch("/api/orders/<int:order_id>/status")
@api_staff_required
def api_set_status(order_id):
    data = request.get_json(silent=True) or {}
    ok, msg, code = change_status(get_db(), order_id, data.get("status"))
    if not ok:
        return jsonify(error=msg), code
    return jsonify(order_id=order_id, status=data["status"])


@app.get("/api/sales")
@api_staff_required
def api_sales():
    date_str, err = logic.parse_date(request.args.get("date"))
    if err:
        return jsonify(error=err), 400
    s = sales_summary(get_db(), date_str)
    return jsonify(date=s["date"], orders=s["orders"], claimed=s["claimed"], total_sales=s["total_cents"] / 100)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
