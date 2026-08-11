"""Generate simple full-order refunds for paid orders."""

from pathlib import Path

import numpy as np
import pandas as pd

from src.generators.business_event_generator import event_factors


REFUND_REASONS = [
    "product_not_as_expected",
    "quality_issue",
    "delivery_issue",
    "changed_mind",
    "other",
]


def generate_refunds(
    orders: pd.DataFrame,
    events: pd.DataFrame,
    seed: int = 45,
) -> pd.DataFrame:
    """Return at most one full-order refund request per paid order."""

    required = {"order_id", "order_time", "payment_amount", "payment_status"}
    missing = required - set(orders.columns)
    if missing:
        raise KeyError(f"orders missing required columns: {sorted(missing)}")

    paid = orders.loc[orders["payment_status"] == "paid"].copy()
    if paid.empty:
        return _empty_refunds()

    rng = np.random.default_rng(seed)
    multiplier = event_factors(
        pd.to_datetime(paid["order_time"]).dt.normalize(),
        events,
    )["refund_multiplier"].to_numpy()
    request_probability = np.clip(0.035 * multiplier, 0, 0.25)
    requested = paid.loc[rng.random(len(paid)) < request_probability].copy()
    if requested.empty:
        return _empty_refunds()

    delay_days = rng.integers(1, 15, len(requested))
    request_time = pd.to_datetime(requested["order_time"]).reset_index(drop=True)
    request_time += pd.to_timedelta(delay_days, unit="D")
    request_time += pd.to_timedelta(rng.integers(0, 24 * 3600, len(requested)), unit="s")
    status = rng.choice(
        ["approved", "rejected", "requested"],
        size=len(requested),
        p=[0.88, 0.08, 0.04],
    )
    approval_delay = pd.to_timedelta(rng.integers(1, 49, len(requested)), unit="h")
    approved_time = pd.Series(pd.NaT, index=range(len(requested)), dtype="datetime64[ns]")
    approved_mask = status == "approved"
    approved_time.loc[approved_mask] = (
        request_time.loc[approved_mask] + approval_delay[approved_mask]
    )
    refund_amount = np.where(
        approved_mask,
        requested["payment_amount"].to_numpy(),
        0.0,
    )

    return pd.DataFrame(
        {
            "refund_id": [f"R{i:08d}" for i in range(1, len(requested) + 1)],
            "order_id": requested["order_id"].to_numpy(),
            "refund_request_time": request_time,
            "refund_status": status,
            "refund_approved_time": approved_time,
            "refund_amount": refund_amount.round(2),
            "refund_reason": rng.choice(REFUND_REASONS, size=len(requested)),
        }
    )


def save_refunds(
    refunds: pd.DataFrame,
    output_path: str | Path = "data/raw/refunds.csv",
) -> None:
    """Save refunds to CSV."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    refunds.to_csv(output_path, index=False, encoding="utf-8-sig")


def _empty_refunds() -> pd.DataFrame:
    return pd.DataFrame(
        columns=[
            "refund_id",
            "order_id",
            "refund_request_time",
            "refund_status",
            "refund_approved_time",
            "refund_amount",
            "refund_reason",
        ]
    )
