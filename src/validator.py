import pandera.pandas as pa

product_schema = pa.DataFrameSchema({
    "product_id": pa.Column(int, unique=True),
    "name": pa.Column(str, pa.Check.str_length(min_value=1)),
    "brand": pa.Column(str, pa.Check.str_length(min_value=1), nullable=True),
    "category": pa.Column(str, pa.Check.str_length(min_value=1)),
    "price_pyg": pa.Column(int, pa.Check.gt(0)),
    "old_price_pyg": pa.Column(int, pa.Check.gt(0), nullable=True),
    "discount_percent": pa.Column(int, pa.Check.in_range(0, 95), nullable=True),
    "url": pa.Column(str, pa.Check.str_startswith("https://www.chacomer.com.py/")),
})
