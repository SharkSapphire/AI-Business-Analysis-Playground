"""Generate order-level last-non-organic-click attribution."""

from pathlib import Path

import pandas as pd


ATTRIBUTION_RULE = "last_non_organic_click_7d"


def generate_order_attribution(
    orders: pd.DataFrame,
    funnel_events: pd.DataFrame,
    refunds: pd.DataFrame,
) -> pd.DataFrame:
    """Attribute each paid order to its latest non-organic product click."""

    paid = orders.loc[
        orders["payment_status"] == "paid",
        ["order_id", "user_id", "order_time", "payment_amount"],
    ].copy()
    paid["order_time"] = pd.to_datetime(paid["order_time"])

    clicks = funnel_events.loc[
        (funnel_events["event_name"] == "product_click")
        & (funnel_events["channel"] != "自然流量"),
        ["user_id", "event_time", "channel", "campaign_id"],
    ].copy()
    clicks["event_time"] = pd.to_datetime(clicks["event_time"])
    paid = paid.sort_values("order_time")
    clicks = clicks.sort_values("event_time").rename(
        columns={
            "event_time": "touch_time",
            "channel": "attributed_channel",
        }
    )
    attribution = pd.merge_asof(
        paid,
        clicks,
        left_on="order_time",
        right_on="touch_time",
        by="user_id",
        direction="backward",
        tolerance=pd.Timedelta(days=7),
    )
    attribution["attributed_channel"] = attribution[
        "attributed_channel"
    ].fillna("organic")
    attribution["campaign_id"] = attribution["campaign_id"].fillna("")
    attribution["attribution_rule"] = ATTRIBUTION_RULE
    attribution["attributed_revenue"] = attribution["payment_amount"]
    approved_refunds = refunds.loc[
        refunds["refund_status"] == "approved",
        ["order_id", "refund_amount"],
    ]
    attribution = attribution.merge(approved_refunds, on="order_id", how="left")
    attribution["refund_amount"] = attribution["refund_amount"].fillna(0)
    attribution["refund_adjusted_revenue"] = (
        attribution["attributed_revenue"] - attribution["refund_amount"]
    ).clip(lower=0)
    return attribution[
        [
            "order_id",
            "user_id",
            "attributed_channel",
            "campaign_id",
            "touch_time",
            "order_time",
            "attribution_rule",
            "attributed_revenue",
            "refund_adjusted_revenue",
        ]
    ]


def save_order_attribution(
    attribution: pd.DataFrame,
    output_path: str | Path = "data/processed/order_attribution.csv",
) -> None:
    """Save order attribution to CSV."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    attribution.to_csv(output_path, index=False, encoding="utf-8-sig")
