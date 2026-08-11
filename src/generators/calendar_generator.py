"""Generate the calendar dimension used by all simulated business data."""

from pathlib import Path

import pandas as pd


def generate_calendar(
    start_date: str = "2024-01-01",
    end_date: str = "2025-12-31",
) -> pd.DataFrame:
    """Return one calendar row per date in the simulation window."""

    dates = pd.date_range(start_date, end_date, freq="D")
    calendar = pd.DataFrame({"date": dates})
    calendar["year"] = calendar["date"].dt.year
    calendar["quarter"] = calendar["date"].dt.quarter
    calendar["month"] = calendar["date"].dt.month
    calendar["week"] = calendar["date"].dt.isocalendar().week.astype(int)
    calendar["weekday"] = calendar["date"].dt.weekday + 1
    calendar["is_weekend"] = calendar["weekday"].isin([6, 7]).astype(int)
    calendar["is_holiday"] = 0
    calendar["holiday_name"] = ""

    holidays = {
        "2024-01-01": "元旦",
        "2024-05-01": "劳动节",
        "2024-10-01": "国庆节",
        "2025-01-01": "元旦",
        "2025-05-01": "劳动节",
        "2025-10-01": "国庆节",
    }
    holiday_names = calendar["date"].dt.strftime("%Y-%m-%d").map(holidays)
    mask = holiday_names.notna()
    calendar.loc[mask, "is_holiday"] = 1
    calendar.loc[mask, "holiday_name"] = holiday_names[mask]
    return calendar


def save_calendar(
    calendar: pd.DataFrame,
    output_path: str | Path = "data/raw/calendar.csv",
) -> None:
    """Save calendar data to CSV."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    calendar.to_csv(output_path, index=False, encoding="utf-8-sig")
