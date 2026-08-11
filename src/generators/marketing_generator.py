"""Generate daily marketing performance derived from paid-channel traffic."""

from pathlib import Path

import numpy as np
import pandas as pd

from src.generators.business_event_generator import event_factors


def generate_marketing(
    traffic: pd.DataFrame,
    events: pd.DataFrame,
    seed: int = 43,
) -> pd.DataFrame:
    """Return marketing performance for channels with positive spend."""

    rng = np.random.default_rng(seed)
    marketing = traffic.loc[traffic["cost"] > 0, ["date", "channel", "pv", "clicks", "cost"]].copy()
    factors = event_factors(
        pd.Series(pd.to_datetime(marketing["date"]).drop_duplicates().sort_values()),
        events,
    ).set_index("date")
    conversion_factor = marketing["date"].map(factors["conversion_multiplier"])
    base_rate = marketing["channel"].map(
        {"信息流广告": 0.045, "小红书": 0.052, "抖音": 0.041, "朋友推荐": 0.065, "搜索引擎": 0.058}
    )
    rate = (base_rate * conversion_factor * rng.normal(1, 0.08, len(marketing))).clip(0.005, 0.30)
    marketing["campaign_id"] = "C-" + marketing["channel"]
    marketing["impressions"] = marketing["pv"]
    marketing["conversions"] = np.minimum(marketing["clicks"], (marketing["clicks"] * rate).round()).astype(int)
    marketing["budget"] = (marketing["cost"] * 1.10).round(2)
    marketing = marketing.rename(columns={"cost": "spend"})
    return marketing[["date", "campaign_id", "channel", "budget", "spend", "impressions", "clicks", "conversions"]]


def save_marketing(
    marketing: pd.DataFrame,
    output_path: str | Path = "data/raw/marketing.csv",
) -> None:
    """Save marketing data to CSV."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    marketing.to_csv(output_path, index=False, encoding="utf-8-sig")
