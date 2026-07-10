from pathlib import Path

import numpy as np
import pandas as pd


def generate_users(n_users: int = 10000, seed: int = 42) -> pd.DataFrame:
    """Generate simulated user profile data."""

    rng = np.random.default_rng(seed)

    cities = ["杭州", "上海", "北京", "深圳", "广州", "成都", "南京", "武汉"]
    province_map = {
        "杭州": "浙江",
        "上海": "上海",
        "北京": "北京",
        "深圳": "广东",
        "广州": "广东",
        "成都": "四川",
        "南京": "江苏",
        "武汉": "湖北",
    }

    users = pd.DataFrame({
        "user_id": [f"U{str(i).zfill(6)}" for i in range(1, n_users + 1)],
        "register_date": pd.to_datetime(
            rng.choice(pd.date_range("2024-01-01", "2025-12-31"), size=n_users)
        ),
        "city": rng.choice(
            cities,
            size=n_users,
            p=[0.18, 0.16, 0.14, 0.13, 0.12, 0.10, 0.09, 0.08],
        ),
        "gender": rng.choice(["女", "男", "未知"], size=n_users, p=[0.48, 0.48, 0.04]),
        "age": rng.normal(loc=30, scale=8, size=n_users).astype(int).clip(18, 60),
        "device": rng.choice(["iOS", "Android", "Web"], size=n_users, p=[0.45, 0.48, 0.07]),
        "register_channel": rng.choice(
            ["自然流量", "信息流广告", "小红书", "抖音", "朋友推荐", "搜索引擎"],
            size=n_users,
            p=[0.25, 0.22, 0.15, 0.18, 0.10, 0.10],
        ),
        "member_level": rng.choice(
            ["普通用户", "银卡", "金卡", "黑卡"],
            size=n_users,
            p=[0.70, 0.18, 0.09, 0.03],
        ),
        "is_active": rng.choice([1, 0], size=n_users, p=[0.82, 0.18]),
    })

    users["province"] = users["city"].map(province_map)

    return users[
        [
            "user_id",
            "register_date",
            "province",
            "city",
            "gender",
            "age",
            "device",
            "register_channel",
            "member_level",
            "is_active",
        ]
    ]


def save_users(users: pd.DataFrame, output_path: str | Path = "data/raw/users.csv") -> None:
    """Save user data to CSV."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    users.to_csv(output_path, index=False, encoding="utf-8-sig")