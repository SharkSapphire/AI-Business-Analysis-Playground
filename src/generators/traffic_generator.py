"""Generate daily channel traffic influenced by business events."""

from pathlib import Path

import numpy as np
import pandas as pd

from src.generators.business_event_generator import event_factors


CHANNELS = {
    "自然流量": (5200, 0.00),
    "信息流广告": (3500, 4200.00),
    "小红书": (2300, 2600.00),
    "抖音": (3000, 3800.00),
    "朋友推荐": (1400, 600.00),
    "搜索引擎": (2600, 2400.00),
}


def generate_traffic(
    calendar: pd.DataFrame,
    events: pd.DataFrame,
    seed: int = 42,
) -> pd.DataFrame:
    """Return one row per date and acquisition channel."""

    rng = np.random.default_rng(seed)
    factors = event_factors(calendar["date"], events).set_index("date")
    rows = []
    for date in pd.to_datetime(calendar["date"]):
        weekend_factor = 1.12 if date.weekday() >= 5 else 1.0
        trend = 1 + (date - pd.Timestamp("2024-01-01")).days * 0.00035
        event_factor = factors.loc[date, "traffic_multiplier"]
        for channel, (base_uv, base_cost) in CHANNELS.items():
            uv = max(1, round(base_uv * weekend_factor * trend * event_factor * rng.normal(1, 0.06)))
            pv = max(uv, round(uv * rng.normal(2.6, 0.15)))
            clicks = min(pv, max(0, round(uv * rng.normal(0.42, 0.025))))
            cost = round(base_cost * event_factor * rng.normal(1, 0.05), 2)
            rows.append((date, channel, pv, uv, clicks, max(0, cost)))
    return pd.DataFrame(rows, columns=["date", "channel", "pv", "uv", "clicks", "cost"])


def save_traffic(
    traffic: pd.DataFrame,
    output_path: str | Path = "data/raw/traffic.csv",
) -> None:
    """Save traffic data to CSV."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    traffic.to_csv(output_path, index=False, encoding="utf-8-sig")
