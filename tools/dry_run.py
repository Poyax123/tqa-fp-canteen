"""Runs the Milestone 3 test cases against the app (through Flask's test client) on a freshly seeded database.
Usage (from the project root):  python tools/dry_run.py
This is an automated check done by the developer. It does NOT replace the manual run in the test case sheet."""
import json, os, re, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
DBFILE = os.path.join(tempfile.mkdtemp(), "dry.db")
os.environ["CANTEEN_DB"] = DBFILE
import app as A, seed, db  # noqa

def fresh():
    seed.seed(DBFILE)
    A.login_throttle = A.logic.LoginThrottle()   # every check starts without a login lockout
    return A.app.test_client()

def q(sql, *args):
    c = db.connect(DBFILE); r = c.execute(sql, args).fetchall(); c.close(); return r

def text(resp):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", resp.get_data(as_text=True), flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t)).strip()

def html(resp): return resp.get_data(as_text=True)
def msg(resp):
    m = re.findall(r'id="message"[^>]*>(.*?)</div>', html(resp), flags=re.S)
    return " | ".join(x.strip() for x in m)
def span(resp, id_):
    m = re.search(rf'id="{id_}"[^>]*>(.*?)</', html(resp), flags=re.S); return m.group(1).strip() if m else None
def login(c): return c.post("/staff/login", data={"username": "staff01", "password": "Canteen123"})
def add(c, i, qty): return c.post("/cart/add", data={"item_id": i, "quantity": qty}, follow_redirects=True)
def n_orders(): return q("SELECT COUNT(*) FROM orders")[0][0]
def stock(i): return q("SELECT stock FROM menu_items WHERE item_id=?", i)[0][0]
def status(i): return q("SELECT status FROM orders WHERE order_id=?", i)[0][0]

R = []
def case(tc, fn):
    try:
        c = fresh(); actual, ok = fn(c)
    except Exception as e:  # a crash is a failure
        actual, ok = f"Unexpected error: {type(e).__name__}: {e}", False
    R.append({"id": tc, "status": "Pass" if ok else "Fail", "actual": actual})

def t_f01(c):
    t = text(c.get("/")); items = [("Chicken Adobo","55.00","12"),("Pancit Canton","40.00","5"),("Fried Egg","15.00","Sold out"),("Iced Tea","20.00","30")]
    ok = all(f"{n} {p} {s}" in t for n,p,s in items)
    return ("All 4 sample items are listed with name, price, and stock (Fried Egg shows Sold out)" if ok else f"Menu text: {t[:200]}"), ok
def t_f02(c):
    r = add(c, 1, 2); h = html(r)
    ok = "Chicken Adobo" in h.split('id="cart"')[1] and 'name="quantity" value="2"' in h
    return ("Cart shows Chicken Adobo with quantity 2" if ok else "Cart does not show Chicken Adobo x2"), ok
def t_f03(c):
    add(c,1,2); r = add(c,4,1); v = span(r,"cart-total"); return f"Cart total shown: {v}", v == "130.00"
def t_f04(c):
    add(c,1,2); add(c,4,1)
    r = c.post("/cart/update", data={"item_id":1,"quantity":1}, follow_redirects=True); a = span(r,"cart-total")
    r = c.post("/cart/remove", data={"item_id":4}, follow_redirects=True); b = span(r,"cart-total")
    return f"Total after quantity change: {a}; after removing Iced Tea: {b}", (a, b) == ("75.00", "55.00")
def t_f05(c):
    r = add(c,2,6); m = msg(r); tot = span(r,"cart-total")
    return f"Message: '{m}'; cart total {tot}", m == "Only 5 left" and tot == "0.00"
def t_f06(c):
    r = add(c,2,5); tot = span(r,"cart-total"); return f"Pancit Canton x5 added; total {tot}", tot == "200.00"
def t_f07(c):
    h = html(c.get("/")); row = h[h.index("Fried Egg"):]; row = row[:row.index("</tr>")]
    ok = "Sold out" in row and re.search(r'id="add-3"[^>]*disabled', row) is not None
    return ("Fried Egg shows 'Sold out' and the Add button is disabled" if ok else "Sold-out item can still be added"), ok
def t_f08(c):
    before = n_orders(); r = c.post("/order", data={"student_name":"Juan Dela Cruz"}, follow_redirects=True)
    m = msg(r); return f"Message: '{m}'; orders before {before}, after {n_orders()}", m == "Your cart is empty" and n_orders() == before
def t_f09(c):
    add(c,4,1); before = n_orders(); r = c.post("/order", data={"student_name":""}, follow_redirects=True)
    return f"Message: '{msg(r)}'; orders {before} -> {n_orders()}; Iced Tea stock {stock(4)}", bool(msg(r)) and n_orders()==before and stock(4)==30
def t_f10(c):
    add(c,1,2); r = c.post("/order", data={"student_name":"Juan Dela Cruz"}, follow_redirects=True)
    no = span(r,"order-number"); ok = no is not None and status(int(no))=="pending" and stock(1)==10
    return f"Order number {no} shown; status {status(int(no)) if no else '-'}; Chicken Adobo stock {stock(1)}", ok
def t_f11(c):
    r = c.get("/?order_no=101"); s = span(r,"order-status"); return f"Status shown: {s}", s=="pending"
def t_f12(c):
    r = c.get("/?order_no=99999"); m = span(r,"track-message"); return f"Message: '{m}'", m=="Order not found"
def t_f13(c):
    login(c); h = html(c.get("/staff/orders")); pos = {n: h.find(f'id="order-{n}"') for n in (100,101,102)}
    ok = all(v>0 for v in pos.values()) and pos[101] < pos[100] and pos[101] < pos[102]
    return "Orders 100, 101, 102 listed with number, items, total, status; pending order 101 is above 100 and 102" if ok else f"Positions: {pos}", ok
def t_f14(c):
    login(c); c.post("/staff/orders/101/status", data={"status":"ready"}); a = status(101)
    c.post("/staff/orders/101/status", data={"status":"claimed"}); b = status(101)
    return f"Status after first click: {a}; after second click: {b}", (a,b)==("ready","claimed")
def t_f15(c):
    login(c); r = c.post("/staff/orders/103/status", data={"status":"claimed"}, follow_redirects=True)
    return f"Message: '{msg(r)}'; status of order 103 is {status(103)}", bool(msg(r)) and status(103)=="pending"
def menu_add(c, name, price, stock_):
    login(c); r = c.post("/staff/menu/add", data={"name":name,"price":price,"stock":stock_}, follow_redirects=True)
    row = q("SELECT price_cents, stock FROM menu_items WHERE name=?", name); return r, (row[0] if row else None)
def t_f16(c):
    r,row = menu_add(c,"Rice","10.00","50"); return f"Message: '{msg(r)}'; saved row (cents, stock): {tuple(row) if row else None}", row is not None and tuple(row)==(1000,50)
def t_f17(c):
    r,row = menu_add(c,"Water","15.00","999"); return f"Message: '{msg(r)}'; saved stock: {row[1] if row else None}", row is not None and row[1]==999
def t_f18(c):
    r,row = menu_add(c,"Juice","25.00","1000"); return f"Message: '{msg(r)}'; item saved: {row is not None}", row is None and bool(msg(r))
def t_f19(c):
    r,row = menu_add(c,"Candy","0.00","10"); return f"Message: '{msg(r)}'; item saved: {row is not None}", row is None and "greater than 0" in msg(r)
def t_f20(c):
    r,row = menu_add(c,"Sugar packet","0.01","10"); return f"Message: '{msg(r)}'; saved price in cents: {row[0] if row else None}", row is not None and row[0]==1
def t_f21(c):
    r = c.post("/staff/login", data={"username":"staff01","password":"wrong123"}); p = c.get("/staff/orders")
    return f"Message: '{msg(r)}'; /staff/orders returns {p.status_code}", "Invalid" in msg(r) and p.status_code==302
def sales(c, d): login(c); return c.get(f"/staff/sales?date={d}")
def t_f22(c):
    r = sales(c,"2026-12-02"); v = (span(r,"sum-orders"), span(r,"sum-claimed"), span(r,"sum-total")); return f"Orders {v[0]}, Claimed {v[1]}, Total sales {v[2]}", v==("3","2","170.00")
def t_f23(c):
    r = sales(c,"2026-01-01"); v = (span(r,"sum-orders"), span(r,"sum-claimed"), span(r,"sum-total")); return f"Orders {v[0]}, Claimed {v[1]}, Total sales {v[2]}", v==("0","0","0.00")
def t_f24(c):
    sales(c,"2026-12-02"); r = c.get("/staff/sales?date=2026-13-45"); h = text(r)
    return f"Message: '{msg(r)}'; page still shows 'Showing: 2026-12-02' with orders {span(r,'sum-orders')}", msg(r)=="Please select a valid date." and "Showing: 2026-12-02" in h and span(r,"sum-orders")=="3"
def t_nf05(c):
    codes = [(p, c.get(p).status_code, c.get(p).headers.get("Location")) for p in ("/staff/orders","/staff/menu","/staff/sales")]
    return "; ".join(f"{p} -> {s} {l}" for p,s,l in codes), all(s==302 and "/staff/login" in (l or "") for _,s,l in codes)
def t_nf07(c):
    login(c); c.post("/staff/menu/add", data={"name":"Test Price","price":"40.5","stock":"3"}); t = text(c.get("/"))
    return ("Menu shows 40.50 and 55.00" if "40.50" in t and "55.00" in t else "Prices are not shown with 2 decimals"), "40.50" in t and "55.00" in t

def jpost(c,u,b): return c.post(u, json=b)
def t_api01(c):
    r = c.get("/api/menu"); d = r.get_json(); return f"Status {r.status_code}; {len(d)} items; keys {sorted(d[0])}", r.status_code==200 and len(d)>=4 and {"name","price","stock"}<=set(d[0])
def t_api02(c):
    r = jpost(c,"/api/orders",{"student_name":"Juan Dela Cruz","items":[{"item_id":1,"quantity":2}]}); d = r.get_json()
    return f"Status {r.status_code}; body {json.dumps(d)}", r.status_code==201 and d.get("status")=="pending" and "order_id" in d
def t_api03(c):
    b = n_orders(); r = jpost(c,"/api/orders",{"student_name":"Juan Dela Cruz","items":[{"item_id":2,"quantity":6}]}); d=r.get_json()
    return f"Status {r.status_code}; body {json.dumps(d)}; orders {b} -> {n_orders()}", r.status_code==400 and d.get("error")=="Only 5 left" and n_orders()==b
def t_api04(c):
    r = c.get("/api/orders/101"); d=r.get_json(); return f"Status {r.status_code}; body {json.dumps(d)}", r.status_code==200 and d["status"]=="pending"
def t_api05(c):
    r = c.get("/api/orders/99999"); return f"Status {r.status_code}; body {json.dumps(r.get_json())}", r.status_code==404 and r.get_json()["error"]=="Order not found"
def apilogin(c): return c.post("/api/login", json={"username":"staff01","password":"Canteen123"})
def t_api06(c):
    apilogin(c); r = c.patch("/api/orders/101/status", json={"status":"ready"}); d=r.get_json(); return f"Status {r.status_code}; body {json.dumps(d)}", r.status_code==200 and d["status"]=="ready"
def t_api07(c):
    apilogin(c); r = c.patch("/api/orders/103/status", json={"status":"claimed"}); return f"Status {r.status_code}; body {json.dumps(r.get_json())}; order 103 is {status(103)}", r.status_code==400 and status(103)=="pending"
def t_api08(c):
    apilogin(c); r = c.get("/api/sales?date=2026-12-02"); d=r.get_json(); return f"Status {r.status_code}; body {json.dumps(d)}", r.status_code==200 and (d["orders"],d["claimed"],d["total_sales"])==(3,2,170.0)

for n in range(1, 25): case(f"TC-F{n:02d}", globals()[f"t_f{n:02d}"])
case("TC-NF05", t_nf05); case("TC-NF07", t_nf07)
for n in range(1, 9): case(f"TC-API{n:02d}", globals()[f"t_api{n:02d}"])

# ---- extra exploratory checks (not in the Milestone 3 sheet) ----
X = []
def probe(name, fn):
    try: X.append({"probe": name, **fn(fresh())})
    except Exception as e: X.append({"probe": name, "result": f"Unexpected error: {type(e).__name__}: {e}", "ok": False})
probe("Remove-from-cart request with a non-numeric item_id", lambda c: (lambda r: {"result": f"HTTP {r.status_code}", "ok": r.status_code < 500})(c.post("/cart/remove", data={"item_id":"abc"})))
probe("Track order with very long number", lambda c: (lambda r: {"result": f"HTTP {r.status_code}", "ok": r.status_code < 500})(c.get("/?order_no=" + "9"*40)))
probe("Name with HTML tags is escaped on the staff page", lambda c: (lambda: (add(c,4,1), c.post("/order", data={"student_name":"<b>x</b>"}), login(c), (lambda t: {"result": "escaped" if "&lt;b&gt;" in t else "NOT escaped", "ok": "&lt;b&gt;" in t})(html(c.get("/staff/orders"))))[-1])())
probe("Place order twice by re-submitting the same form after success (cart already cleared)", lambda c: (lambda: (add(c,4,1), c.post("/order", data={"student_name":"A"}), (lambda r: {"result": f"second submit message: '{msg(c.post('/order', data={'student_name':'A'}, follow_redirects=True))}'", "ok": True})(None))[-1])())
probe("Staff login is blocked after 5 wrong passwords", lambda c: (lambda: [c.post('/staff/login', data={'username':'staff01','password':f'bad{i}'}) for i in range(5)] and (lambda r: {"result": msg(r), "ok": "Too many failed attempts" in msg(r)})(c.post('/staff/login', data={'username':'staff01','password':'Canteen123'}, follow_redirects=True)))())
probe("State-changing POST without any CSRF token is accepted", lambda c: (lambda r: {"result": f"POST /cart/add without token -> HTTP {r.status_code} (no token required)", "ok": False})(c.post("/cart/add", data={"item_id":1,"quantity":1})))
probe("Cart quantity field larger than 20 for one item via two adds", lambda c: (lambda: (add(c,4,15), (lambda r: {"result": msg(r), "ok": "at most 20" in msg(r)})(add(c,4,10)))[-1])())
probe("API: POST /api/orders with item_id as text", lambda c: (lambda r: {"result": f"HTTP {r.status_code} {json.dumps(r.get_json())}", "ok": r.status_code == 400})(c.post("/api/orders", json={"student_name":"A","items":[{"item_id":"x","quantity":1}]})))
probe("API: POST /api/orders with body that is a JSON list", lambda c: (lambda r: {"result": f"HTTP {r.status_code}", "ok": r.status_code == 400})(c.post("/api/orders", json=[1,2])))
probe("API: sales with date missing", lambda c: (apilogin(c), (lambda r: {"result": f"HTTP {r.status_code} {json.dumps(r.get_json())}", "ok": r.status_code == 400})(c.get("/api/sales")))[-1])
probe("Staff adds item with HTML in the name", lambda c: (login(c), c.post("/staff/menu/add", data={"name":"<i>Tea</i>","price":"5","stock":"5"}), (lambda t: {"result": "escaped on menu page" if "&lt;i&gt;" in t else "NOT escaped", "ok": "&lt;i&gt;" in t})(html(c.get("/"))))[-1])

out = {"results": R, "probes": X}
json.dump(out, open(ROOT / "tools" / "dry_run_results.json", "w"), indent=1)
w = max(len(r["id"]) for r in R)
for r in R: print(f"{r['id']:<{w}}  {r['status']:<5}  {r['actual']}")
print(f"\nPassed {sum(r['status']=='Pass' for r in R)} of {len(R)}")
print("\nExploratory probes:")
for p in X: print(("OK   " if p["ok"] else "ISSUE"), p["probe"], "->", p["result"])
