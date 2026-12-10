import pandas as pd

from src.validator import product_schema

products = pd.read_json("data/raw.json", dtype=False)
products = products.rename(columns={"price": "price_pyg", "old_price": "old_price_pyg"})
for column in ["name", "brand", "category"]:
    products[column] = products[column].astype("string").str.split().str.join(" ").replace("", pd.NA)
products["name"] = products["name"].str.upper()
products["brand"] = products["brand"].str.upper()

products["url"] = products["url"].str.replace(r"[?#].*$", "", regex=True)
products["product_id"] = pd.to_numeric(products["product_id"], errors="coerce").astype("Int64")
for column in ["price_pyg", "old_price_pyg"]:
    digits = products[column].astype("string").str.replace(r"\D", "", regex=True)
    products[column] = pd.to_numeric(digits, errors="coerce").astype("Int64")
products["discount_percent"] = pd.to_numeric(
    products.pop("discount").astype("string").str.extract(r"(\d+)%", expand=False), errors="coerce"
).astype("Int64")

products = products.dropna(subset=["product_id", "name", "category", "price_pyg"])
products = products[products["price_pyg"] > 0]
products.loc[products["old_price_pyg"] <= products["price_pyg"], "old_price_pyg"] = pd.NA
products = products.drop_duplicates("product_id")
products = products.astype({"product_id": "int64", "price_pyg": "int64"})
if len(products) < 100:
    raise ValueError(f"Only {len(products)} valid products. At least 100 are required.")

products = product_schema.validate(products)
products.to_json("data/clean.json", orient="records", force_ascii=False)
print(f"cleaned {len(products)} unique gym products")
