import sqlite3
from pathlib import Path

import pandas as pd

products = pd.read_json("data/clean.json")
if len(products) < 200:
    raise ValueError("At least 200 clean products are required to replace the database.")
with sqlite3.connect("data/next.db") as db:
    products.to_sql("dairy_products", db, if_exists="replace", index=False, dtype={
        "product_id": "INTEGER PRIMARY KEY", "name": "TEXT NOT NULL", "category": "TEXT NOT NULL",
        "price_kzt": "INTEGER NOT NULL CHECK (price_kzt > 0)",
        "rating": "REAL CHECK (rating BETWEEN 0 AND 5)", "url": "TEXT NOT NULL",
    })
db.close()
Path("data/next.db").replace("data/output.db")
print(f"loaded {len(products)} products into dairy_products")
