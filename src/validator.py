import pandera.pandas as pa

product_schema = pa.DataFrameSchema({
    "product_id": pa.Column(int, unique=True),
    "name": pa.Column(str, pa.Check.str_length(min_value=1)),
    "category": pa.Column(str, pa.Check.str_length(min_value=1)),
    "price_kzt": pa.Column(int, pa.Check.gt(0)),
    "rating": pa.Column(float, pa.Check.in_range(0, 5), nullable=True, coerce=True),
    "url": pa.Column(str, pa.Check.str_startswith("https://arbuz.kz/")),
})
