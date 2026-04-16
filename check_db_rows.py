import sqlite3, os
base = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(base, "Database", "store.db")
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT * FROM payment_config;")
rows = cur.fetchall()
print(f"Rows count: {len(rows)}")
for r in rows:
    print(r)
conn.close()
