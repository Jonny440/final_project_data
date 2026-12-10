import sqlite3
from pathlib import Path

import pandas as pd

products = pd.read_json("data/clean.json")
if len(products) < 100:
    raise ValueError("At least 100 clean products are required to replace the database.")
with sqlite3.connect("data/next.db") as db:
    products.to_sql("gym_products", db, if_exists="replace", index=False, dtype={
        "product_id": "INTEGER PRIMARY KEY", "name": "TEXT NOT NULL",
        "brand": "TEXT", "category": "TEXT NOT NULL",
        "price_pyg": "INTEGER NOT NULL CHECK (price_pyg > 0)",
        "old_price_pyg": "INTEGER CHECK (old_price_pyg > 0)",
        "discount_percent": "INTEGER CHECK (discount_percent BETWEEN 0 AND 95)",
        "url": "TEXT NOT NULL UNIQUE",
    })
db.close()
Path("data/next.db").replace("data/output.db")
print(f"loaded {len(products)} products into gym_products")
