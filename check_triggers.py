import sqlite3
import os

path = os.path.join('Database', 'store.db')
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger'")
triggers = cur.fetchall()
if triggers:
    print("TRIGGERS FOUND:")
    for name, sql in triggers:
        print(f"Name: {name}\nSQL: {sql}\n")
else:
    print("No triggers found.")
conn.close()
