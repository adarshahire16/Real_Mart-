import os
import re

def search_product_references():
    base = os.getcwd()
    patterns = [
        re.compile(r"['\"]+[^'\" ]*product[^'\" ]*['\"]+", re.IGNORECASE),
        re.compile(r"INSERT\s+INTO\s+product", re.IGNORECASE),
        re.compile(r"FROM\s+product", re.IGNORECASE),
        re.compile(r"UPDATE\s+product", re.IGNORECASE),
        re.compile(r"DELETE\s+FROM\s+product", re.IGNORECASE),
    ]
    
    for root, dirs, files in os.walk(base):
        for file in files:
            if file.endswith('.py'):
                path = os.path.join(root, file)
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        for i, line in enumerate(f, 1):
                            for p in patterns:
                                if p.search(line):
                                    # Filter out common UI strings that ARENT table names
                                    if "Add product" in line or "Update product" in line or "Product ID" in line:
                                        continue
                                    print(f"FOUND in {file}:{i}: {line.strip()}")
                except:
                    pass

if __name__ == "__main__":
    search_product_references()
