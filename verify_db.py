import sqlite3
import os

def check_columns():
    db_path = os.path.join("Database", "store.db")
    conn = sqlite3.connect(db_path)
    cur = conn.execute("PRAGMA table_info(bill)")
    columns = [row[1] for row in cur.fetchall()]
    print("Columns in bill table:", columns)
    
    expected = ["card_no", "card_holder", "card_expiry", "upi_id_used"]
    for col in expected:
        if col in columns:
            print(f"OK: Column {col} exists.")
        else:
            print(f"ERROR: Column {col} is missing!")
    conn.close()

if __name__ == "__main__":
    check_columns()
