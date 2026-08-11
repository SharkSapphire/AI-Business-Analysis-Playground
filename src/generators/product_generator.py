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
    {
        "product_id": "P0006",
        "product_name": "便携榨汁杯",
        "category": "家用电器",
        "price": 159.00,
    },
    {
        "product_id": "P0007",
        "product_name": "机械键盘",
        "category": "数码配件",
        "price": 369.00,
    },
    {
        "product_id": "P0008",
        "product_name": "降噪睡眠耳塞",
        "category": "数码配件",
        "price": 189.00,
    },
    {
        "product_id": "P0009",
        "product_name": "多功能收纳盒",
        "category": "家居用品",
        "price": 79.00,
    },
    {
        "product_id": "P0010",
        "product_name": "香薰加湿器",
        "category": "家用电器",
        "price": 169.00,
    },
    {
        "product_id": "P0011",
        "product_name": "城市骑行头盔",
        "category": "运动户外",
        "price": 229.00,
    },
    {
        "product_id": "P0012",
        "product_name": "折叠露营椅",
        "category": "运动户外",
        "price": 139.00,
    },
    {
        "product_id": "P0013",
        "product_name": "真皮卡包",
        "category": "箱包",
        "price": 119.00,
    },
    {
        "product_id": "P0014",
        "product_name": "旅行收纳袋",
        "category": "箱包",
        "price": 99.00,
    },
    {
        "product_id": "P0015",
        "product_name": "可调节电脑支架",
        "category": "数码配件",
        "price": 149.00,
    },
    {
        "product_id": "P0016",
        "product_name": "智能体脂秤",
        "category": "家用电器",
        "price": 199.00,
    },
    {
        "product_id": "P0017",
        "product_name": "纯棉四件套",
        "category": "家居用品",
        "price": 399.00,
    },
    {
        "product_id": "P0018",
        "product_name": "不锈钢保鲜盒",
        "category": "家居用品",
        "price": 109.00,
    },
    {
        "product_id": "P0019",
        "product_name": "速干运动毛巾",
        "category": "运动户外",
        "price": 59.00,
    },
    {
        "product_id": "P0020",
        "product_name": "防泼水旅行包",
        "category": "箱包",
        "price": 259.00,
    },
]


def generate_products() -> pd.DataFrame:
    """Return a product catalog dataset with 20 fixed products."""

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
