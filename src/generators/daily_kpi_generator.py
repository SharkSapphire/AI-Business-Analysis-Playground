"""Aggregate generated source data into the daily KPI fact table."""

from pathlib import Path

import numpy as np
import pandas as pd

from src.generators.business_event_generator import event_factors


def generate_daily_kpi(
    calendar: pd.DataFrame,
    users: pd.DataFrame,
    orders: pd.DataFrame,
    traffic: pd.DataFrame,
    marketing: pd.DataFrame,
    events: pd.DataFrame,
    payment_attempts: pd.DataFrame | None = None,
    refunds: pd.DataFrame | None = None,
    order_attribution: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Return one row per date with core business performance indicators."""

    dates = pd.DataFrame({"date": pd.to_datetime(calendar["date"])})
    order_data = orders.assign(date=pd.to_datetime(orders["order_time"]).dt.normalize())
    successful = order_data[order_data["payment_status"] == "paid"]
    order_daily = successful.groupby("date").agg(
        order_count=("order_id", "nunique"),
        paying_users=("user_id", "nunique"),
        gmv=("amount", "sum"),
        revenue=("payment_amount", "sum"),
    )
    refund_daily = _refund_metrics_t1(successful, refunds)
    payment_daily = _payment_metrics(payment_attempts)
    attribution_daily = _attribution_metrics(order_attribution)
    traffic_daily = traffic.groupby("date").agg(pv=("pv", "sum"), uv=("uv", "sum"), clicks=("clicks", "sum"))
    marketing_daily = marketing.groupby("date").agg(marketing_spend=("spend", "sum"), marketing_conversions=("conversions", "sum"))
    users_daily = users.assign(date=pd.to_datetime(users["register_date"]).dt.normalize()).groupby("date").agg(new_users=("user_id", "nunique"))

    result = (
        dates.join(order_daily, on="date")
        .join(refund_daily, on="date")
        .join(payment_daily, on="date")
        .join(attribution_daily, on="date")
        .join(traffic_daily, on="date")
        .join(marketing_daily, on="date")
        .join(users_daily, on="date")
    )
    numeric = [
        "order_count", "paying_users", "gmv", "revenue", "refund_orders",
        "refund_amount", "payment_attempts", "failed_payment_attempts",
        "attributed_revenue", "refund_adjusted_attributed_revenue",
        "pv", "uv", "clicks", "marketing_spend", "marketing_conversions",
        "new_users",
    ]
    result[numeric] = result[numeric].fillna(0)
    result["refund_adjusted_revenue_t1"] = (
        result["revenue"] - result["refund_amount"]
    ).clip(lower=0)
    result["conversion_rate"] = np.where(result["uv"] > 0, result["order_count"] / result["uv"], 0)
    result["average_order_value"] = np.where(result["order_count"] > 0, result["revenue"] / result["order_count"], 0)
    result["refund_rate"] = np.where(result["order_count"] > 0, result["refund_orders"] / result["order_count"], 0)
    result["payment_failure_rate"] = np.where(
        result["payment_attempts"] > 0,
        result["failed_payment_attempts"] / result["payment_attempts"],
        0,
    )
    result["roi"] = np.where(
        result["marketing_spend"] > 0,
        result["refund_adjusted_attributed_revenue"] / result["marketing_spend"],
        0,
    )
    factors = event_factors(result["date"], events)
    result["event_ids"] = factors["event_ids"]
    result["event_names"] = factors["event_names"]
    integer_columns = [
        "order_count", "paying_users", "refund_orders", "payment_attempts",
        "failed_payment_attempts", "pv", "uv", "clicks",
        "marketing_conversions", "new_users",
    ]
    result[integer_columns] = result[integer_columns].astype(int)
    money_columns = [
        "gmv", "revenue", "refund_amount", "refund_adjusted_revenue_t1",
        "attributed_revenue", "refund_adjusted_attributed_revenue",
        "marketing_spend", "average_order_value",
    ]
    result[money_columns] = result[money_columns].round(2)
    rate_columns = ["conversion_rate", "refund_rate", "payment_failure_rate", "roi"]
    result[rate_columns] = result[rate_columns].round(4)
    return result


def save_daily_kpi(
    daily_kpi: pd.DataFrame,
    output_path: str | Path = "data/processed/daily_kpi.csv",
) -> None:
    """Save daily KPI data to CSV."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    daily_kpi.to_csv(output_path, index=False, encoding="utf-8-sig")


def _refund_metrics_t1(
    successful_orders: pd.DataFrame,
    refunds: pd.DataFrame | None,
) -> pd.DataFrame:
    """Aggregate approved refunds to order date using a T+1 cutoff."""

    empty = pd.DataFrame(columns=["refund_orders", "refund_amount"])
    empty.index.name = "date"
    if refunds is None or refunds.empty:
        return empty

    approved = refunds.loc[refunds["refund_status"] == "approved"].copy()
    if approved.empty:
        return empty
    approved["refund_approved_time"] = pd.to_datetime(
        approved["refund_approved_time"]
    )
    cohort = successful_orders[
        ["order_id", "date"]
    ].merge(approved[["order_id", "refund_approved_time", "refund_amount"]], on="order_id")
    cutoff = cohort["date"] + pd.Timedelta(days=2)
    cohort = cohort.loc[cohort["refund_approved_time"] < cutoff]
    return cohort.groupby("date").agg(
        refund_orders=("order_id", "nunique"),
        refund_amount=("refund_amount", "sum"),
    )


def _payment_metrics(
    payment_attempts: pd.DataFrame | None,
) -> pd.DataFrame:
    empty = pd.DataFrame(columns=["payment_attempts", "failed_payment_attempts"])
    empty.index.name = "date"
    if payment_attempts is None or payment_attempts.empty:
        return empty
    attempts = payment_attempts.copy()
    attempts["date"] = pd.to_datetime(attempts["validation_time"]).dt.normalize()
    attempts["is_failed"] = (attempts["payment_result"] == "failed").astype(int)
    return attempts.groupby("date").agg(
        payment_attempts=("payment_attempt_id", "nunique"),
        failed_payment_attempts=("is_failed", "sum"),
    )


def _attribution_metrics(
    attribution: pd.DataFrame | None,
) -> pd.DataFrame:
    empty = pd.DataFrame(
        columns=["attributed_revenue", "refund_adjusted_attributed_revenue"]
    )
    empty.index.name = "date"
    if attribution is None or attribution.empty:
        return empty
    paid_channels = attribution.loc[
        attribution["attributed_channel"] != "organic"
    ].copy()
    paid_channels["date"] = pd.to_datetime(paid_channels["order_time"]).dt.normalize()
    return paid_channels.groupby("date").agg(
        attributed_revenue=("attributed_revenue", "sum"),
        refund_adjusted_attributed_revenue=("refund_adjusted_revenue", "sum"),
    )
