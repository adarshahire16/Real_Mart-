"""Create SQLite schema, migrate columns, and seed data for Real Mart."""
import csv
import os
import sqlite3

# Demo catalog: fresh produce & grocery (category, name, stock, mrp, cost, vendor).
# product_subcat is deprecated — always stored as "" in DB.
SAMPLE_PRODUCTS = [
    ("Fresh Fruits", "Bananas (Ripe) 1 dozen", 80, 60.0, 42.0, "9876543210"),
    ("Fresh Fruits", "Shimla Apples 1kg", 55, 220.0, 165.0, "9876543210"),
    ("Fresh Fruits", "Alphonso Mangoes 1kg", 40, 320.0, 250.0, "9876543210"),
    ("Fresh Fruits", "Seedless Grapes 500g", 65, 95.0, 68.0, "9876543210"),
    ("Fresh Vegetables", "Farm Tomatoes 1kg", 90, 55.0, 35.0, "9876543210"),
    ("Fresh Vegetables", "Onions (Nasik) 1kg", 120, 42.0, 28.0, "9876543210"),
    ("Fresh Vegetables", "Potatoes 1kg", 100, 38.0, 24.0, "9876543210"),
    ("Fresh Vegetables", "Button Mushrooms 200g", 45, 85.0, 55.0, "9876543210"),
    ("Leafy & Herbs", "Coriander Bunch", 70, 25.0, 12.0, "9876543210"),
    ("Leafy & Herbs", "Curry Leaves 1 pack", 60, 18.0, 8.0, "9876543210"),
    ("Leafy & Herbs", "Baby Spinach 250g", 50, 55.0, 35.0, "9876543210"),
    ("Dairy", "Toned Milk 1L", 85, 60.0, 48.0, "9876543210"),
    ("Dairy", "Farm Fresh Curd 400g", 65, 48.0, 32.0, "9876543210"),
    ("Bakery", "Whole Wheat Bread 400g", 40, 55.0, 38.0, "9876543210"),
    ("Staples", "Basmati Rice 5kg", 35, 520.0, 430.0, "9876543210"),
    ("Staples", "Cold-pressed Mustard Oil 1L", 50, 195.0, 150.0, "9876543210"),
    ("Staples", "Toor Dal 1kg", 60, 145.0, 110.0, "9876543210"),
    ("Beverages", "Packaged Water 1L", 150, 20.0, 12.0, "9876543210"),
    ("Beverages", "Tender Coconut 1 pc", 40, 65.0, 45.0, "9876543210"),
]


def db_path():
    base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "Database", "store.db")


def _table_columns(conn, table):
    cur = conn.execute(f"PRAGMA table_info({table})")
    return {row[1] for row in cur.fetchall()}


def migrate_schema(conn):
    """Add bill payment columns; drop use of inventory subcategory."""
    cols = _table_columns(conn, "bill")
    alters = [
        ("payment_method", "TEXT DEFAULT 'Cash'"),
        ("cash_tendered", "REAL"),
        ("change_amount", "REAL"),
        ("bill_time", "TEXT"),
        ("card_no", "TEXT"),
        ("card_holder", "TEXT"),
        ("card_expiry", "TEXT"),
        ("upi_id_used", "TEXT"),
        ("total_amount", "REAL DEFAULT 0.0"),
    ]
    for name, typ in alters:
        if name not in cols:
            conn.execute(f"ALTER TABLE bill ADD COLUMN {name} {typ}")

    conn.execute(
        "UPDATE raw_inventory SET product_subcat = '' WHERE product_subcat IS NULL OR TRIM(product_subcat) = '-'"
    )

    # Migrate inventory
    inv_cols = _table_columns(conn, "raw_inventory")
    if "expiry_date" not in inv_cols:
        conn.execute("ALTER TABLE raw_inventory ADD COLUMN expiry_date TEXT DEFAULT 'N/A'")


def parse_bill_row(row):
    """Map SELECT * FROM bill tuple to dict (handles pre-migration 5-tuple rows)."""
    r = list(row)
    out = {
        "bill_no": r[0],
        "date": r[1],
        "customer_name": r[2],
        "customer_no": r[3],
        "bill_details": r[4],
        "payment_method": "Cash",
        "cash_tendered": None,
        "change_amount": None,
        "bill_time": "",
        "card_no": None,
        "card_holder": None,
        "card_expiry": None,
        "upi_id_used": None,
    }
    if len(r) > 5 and r[5] is not None:
        out["payment_method"] = r[5] or "Cash"
    if len(r) > 6:
        out["cash_tendered"] = r[6]
    if len(r) > 7:
        out["change_amount"] = r[7]
    if len(r) > 8 and r[8]:
        out["bill_time"] = r[8]
    if len(r) > 9:
        out["card_no"] = r[9]
    if len(r) > 10:
        out["card_holder"] = r[10]
    if len(r) > 11:
        out["card_expiry"] = r[11]
    if len(r) > 12:
        out["upi_id_used"] = r[12]
    return out


def sync_catalog_products(cur):
    """Insert sample SKUs when missing (keeps catalog relevant without wiping user data)."""
    for cat, name, stock, mrp, cost, vendor in SAMPLE_PRODUCTS:
        cur.execute("SELECT 1 FROM raw_inventory WHERE product_name = ?", (name,))
        if cur.fetchone():
            continue
        cur.execute(
            "INSERT INTO raw_inventory(product_name, product_cat, product_subcat, stock, mrp, cost_price, vendor_phn) VALUES(?,?,?,?,?,?,?)",
            (name, cat, "", stock, mrp, cost, vendor),
        )


def ensure_database():
    db_dir = os.path.dirname(db_path())
    os.makedirs(db_dir, exist_ok=True)

    conn = sqlite3.connect(db_path())
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS employee (
                emp_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                contact_num TEXT NOT NULL,
                address TEXT NOT NULL,
                aadhar_num TEXT NOT NULL,
                password TEXT NOT NULL,
                designation TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS raw_inventory (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                product_cat TEXT NOT NULL,
                product_subcat TEXT NOT NULL,
                stock INTEGER NOT NULL,
                mrp REAL NOT NULL,
                cost_price REAL NOT NULL,
                vendor_phn TEXT,
                expiry_date TEXT DEFAULT 'N/A'
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS bill (
                bill_no TEXT PRIMARY KEY,
                date TEXT NOT NULL,
                customer_name TEXT NOT NULL,
                customer_no TEXT NOT NULL,
                bill_details TEXT NOT NULL,
                total_amount REAL DEFAULT 0.0
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS payment_config (
                qr_id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                upi_id TEXT,
                payee_name TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        migrate_schema(conn)

        cur = conn.cursor()
        cur.execute("SELECT 1 FROM settings WHERE key = 'payment_pin'")
        if not cur.fetchone():
            cur.execute("INSERT INTO settings (key, value) VALUES ('payment_pin', '1234')")
        
        cur.execute("SELECT COUNT(*) FROM employee")
        if cur.fetchone()[0] == 0:
            cur.execute(
                "INSERT INTO employee(emp_id, name, contact_num, address, aadhar_num, password, designation) VALUES(?,?,?,?,?,?,?)",
                (
                    "EMP0000",
                    "Master Admin",
                    "9876543210",
                    "Store HQ",
                    "123456789012",
                    "admin",
                    "Admin",
                ),
            )
        else:
            cur.execute(
                "SELECT COUNT(*) FROM employee WHERE designation = ?",
                ("Admin",),
            )
            if cur.fetchone()[0] == 0:
                cur.execute(
                    """INSERT OR REPLACE INTO employee(
                        emp_id, name, contact_num, address, aadhar_num, password, designation
                    ) VALUES(?,?,?,?,?,?,?)""",
                    (
                        "EMP0000",
                        "Master Admin",
                        "9876543210",
                        "Store HQ",
                        "123456789012",
                        "admin",
                        "Admin",
                    ),
                )

        cur.execute("SELECT COUNT(*) FROM raw_inventory")
        if cur.fetchone()[0] == 0:
            csv_file = os.path.join(db_dir, "raw_inventory.csv")
            if os.path.isfile(csv_file):
                with open(csv_file, newline="", encoding="utf-8") as f:
                    for row in csv.DictReader(f):
                        vendor = (row.get("vendor_phn") or "").strip() or "9876543210"
                        cp = row.get("cost_price") or "0"
                        try:
                            cost_price = float(cp)
                        except ValueError:
                            cost_price = 0.0
                        sub = (row.get("product_subcat") or "").strip()
                        cur.execute(
                            "INSERT INTO raw_inventory(product_name, product_cat, product_subcat, stock, mrp, cost_price, vendor_phn) VALUES(?,?,?,?,?,?,?)",
                            (
                                row["product_name"],
                                row["product_cat"],
                                sub,
                                int(row["stock"]),
                                float(row["mrp"]),
                                cost_price,
                                vendor,
                            ),
                        )
        sync_catalog_products(cur)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    ensure_database()
