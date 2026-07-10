"""Generate deterministic simulated product catalog data."""

from pathlib import Path

import pandas as pd


PRODUCTS = [
    {
        "product_id": "P0001",
        "product_name": "智能保温杯",
        "category": "家居用品",
        "price": 129.00,
    },
    {
        "product_id": "P0002",
        "product_name": "无线蓝牙耳机",
        "category": "数码配件",
        "price": 299.00,
    },
    {
        "product_id": "P0003",
        "product_name": "轻量通勤背包",
        "category": "箱包",
        "price": 199.00,
    },
    {
        "product_id": "P0004",
        "product_name": "护眼台灯",
        "category": "家用电器",
        "price": 239.00,
    },
    {
        "product_id": "P0005",
        "product_name": "运动瑜伽垫",
        "category": "运动户外",
        "price": 89.00,
    },
]


def generate_products() -> pd.DataFrame:
    """Return a product catalog dataset with five fixed products."""

    return pd.DataFrame(PRODUCTS)[
        ["product_id", "product_name", "category", "price"]
    ]


def save_products(
    products: pd.DataFrame,
    output_path: str | Path = "data/raw/products.csv",
) -> None:
    """Save generated product data to a CSV file.

    Args:
        products: Product data returned by ``generate_products``.
        output_path: Destination CSV path. Parent directories are created when needed.
    """

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    products.to_csv(output_path, index=False, encoding="utf-8-sig")
