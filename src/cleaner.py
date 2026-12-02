import pandas as pd

from src.validator import product_schema

products = pd.read_json("data/raw.json", dtype=False)
for column in ["name", "category"]:
    products[column] = products[column].str.split().str.join(" ").replace("", pd.NA)

products["url"] = products["url"].str.replace(r"[?#].*$", "", regex=True)
products["product_id"] = products["url"].str.extract(r"/catalog/item/(\d+)-", expand=False)
price = products.pop("price").astype("string").str.replace(r"\s+", "", regex=True)
products["price_kzt"] = pd.to_numeric(price.str.extract(r"^(\d+)₸$", expand=False))
rating = pd.to_numeric(products["rating"].astype("string").str.replace(",", "."), errors="coerce")
products["rating"] = rating.where(rating.between(0, 5))
products = products.dropna(subset=["product_id", "name", "category", "price_kzt"])
products = products[products["price_kzt"] > 0].drop_duplicates("product_id")
products = products.astype({"product_id": "int64", "price_kzt": "int64"})
if len(products) < 200:
    raise ValueError(f"Only {len(products)} valid products. At least 200 are required.")

products = product_schema.validate(products)
products.to_json("data/clean.json", orient="records", force_ascii=False)
print(f"cleaned {len(products)} unique products")
