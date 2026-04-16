import sqlite3
import os

path = os.path.join('Database', 'store.db')
if not os.path.exists(path):
    print(f"Database not found at {path}")
else:
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cur.fetchall()
    print("TABLES FOUND:", [t[0] for t in tables])
    
    for table in [t[0] for t in tables]:
        cur.execute(f"PRAGMA table_info({table})")
        cols = cur.fetchall()
        print(f"\nTABLE {table} COLUMNS:")
        for col in cols:
            print(f"  {col[1]} ({col[2]})")
    conn.close()
