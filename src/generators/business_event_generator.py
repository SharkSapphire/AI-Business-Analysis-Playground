"""Define deterministic business events that drive simulated performance."""

from pathlib import Path

import pandas as pd


EVENTS = [
    ("E001", "2024-03-08", "2024-03-12", "marketing", "春季拉新活动", 1.25, 1.12, 1.20, 1.05),
    ("E002", "2024-06-15", "2024-06-20", "promotion", "618大促", 1.65, 1.25, 1.60, 1.35),
    ("E003", "2024-08-15", "2024-08-15", "incident", "支付系统故障", 0.92, 0.35, 1.00, 1.00),
    ("E004", "2024-11-01", "2024-11-11", "promotion", "双11活动", 1.80, 1.28, 1.75, 1.40),
    ("E005", "2025-03-08", "2025-03-12", "marketing", "春季拉新活动", 1.30, 1.15, 1.25, 1.08),
    ("E006", "2025-06-15", "2025-06-20", "promotion", "618大促", 1.70, 1.28, 1.65, 1.40),
    ("E007", "2025-08-15", "2025-08-15", "incident", "支付系统故障", 0.90, 0.30, 1.00, 1.00),
    ("E008", "2025-09-01", "2025-09-14", "competition", "竞品集中促销", 0.78, 0.90, 0.75, 0.90),
    ("E009", "2025-11-01", "2025-11-11", "promotion", "双11活动", 1.85, 1.30, 1.80, 1.45),
    ("E010", "2025-12-10", "2025-12-20", "product", "会员权益升级", 1.08, 1.12, 1.15, 1.00),
]


def generate_business_events() -> pd.DataFrame:
    """Return business events and their metric multipliers."""

    columns = [
        "event_id", "start_date", "end_date", "event_type", "event_name",
        "traffic_multiplier", "conversion_multiplier", "order_multiplier",
        "refund_multiplier",
    ]
    events = pd.DataFrame(EVENTS, columns=columns)
    events[["start_date", "end_date"]] = events[["start_date", "end_date"]].apply(
        pd.to_datetime
    )
    return events


def event_factors(dates: pd.Series, events: pd.DataFrame) -> pd.DataFrame:
    """Return combined event multipliers and event labels for each date."""

    result = pd.DataFrame({"date": pd.to_datetime(dates).reset_index(drop=True)})
    for column in [
        "traffic_multiplier", "conversion_multiplier", "order_multiplier",
        "refund_multiplier",
    ]:
        result[column] = 1.0
    result["event_ids"] = ""
    result["event_names"] = ""

    for event in events.itertuples(index=False):
        mask = result["date"].between(event.start_date, event.end_date)
        for column in [
            "traffic_multiplier", "conversion_multiplier", "order_multiplier",
            "refund_multiplier",
        ]:
            result.loc[mask, column] *= getattr(event, column)
        result.loc[mask, "event_ids"] = result.loc[mask, "event_ids"].map(
            lambda value: ",".join(filter(None, [value, event.event_id]))
        )
        result.loc[mask, "event_names"] = result.loc[mask, "event_names"].map(
            lambda value: ",".join(filter(None, [value, event.event_name]))
        )
    return result


def save_business_events(
    events: pd.DataFrame,
    output_path: str | Path = "data/raw/business_events.csv",
) -> None:
    """Save business events to CSV."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    events.to_csv(output_path, index=False, encoding="utf-8-sig")
