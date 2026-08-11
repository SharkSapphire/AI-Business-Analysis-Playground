"""Generate payment attempts linked to confirmed orders."""

from pathlib import Path

import numpy as np
import pandas as pd


FAILURE_REASONS = [
    "insufficient_balance",
    "network_error",
    "payment_system_incident",
    "other",
]


def generate_payment_attempts(
    orders: pd.DataFrame,
    events: pd.DataFrame,
    seed: int = 44,
) -> pd.DataFrame:
    """Return payment attempts consistent with each order's payment outcome."""

    required = {"order_id", "order_time", "payment_status"}
    missing = required - set(orders.columns)
    if missing:
        raise KeyError(f"orders missing required columns: {sorted(missing)}")

    rng = np.random.default_rng(seed)
    incident_dates = _incident_dates(events)
    rows: list[dict[str, object]] = []
    attempt_number = 1

    for order in orders.itertuples(index=False):
        if order.payment_status == "pending":
            continue

        order_time = pd.Timestamp(order.order_time)
        attempts_for_order = 1
        if order.payment_status == "paid" and rng.random() < 0.12:
            attempts_for_order = 2
        elif order.payment_status == "failed" and rng.random() < 0.18:
            attempts_for_order = 2

        for attempt_index in range(attempts_for_order):
            is_last = attempt_index == attempts_for_order - 1
            result = (
                "success"
                if order.payment_status == "paid" and is_last
                else "failed"
            )
            start_time = order_time + pd.Timedelta(
                minutes=int(rng.integers(1 + attempt_index * 3, 4 + attempt_index * 5))
            )
            validation_time = start_time + pd.Timedelta(
                seconds=int(rng.integers(5, 50))
            )
            failure_reason = (
                ""
                if result == "success"
                else _failure_reason(rng, order_time.normalize() in incident_dates)
            )
            rows.append(
                {
                    "payment_attempt_id": f"PA{attempt_number:09d}",
                    "order_id": order.order_id,
                    "payment_start_time": start_time,
                    "validation_time": validation_time,
                    "payment_result": result,
                    "failure_reason": failure_reason,
                    "payment_success_time": (
                        validation_time if result == "success" else pd.NaT
                    ),
                }
            )
            attempt_number += 1

    return pd.DataFrame(
        rows,
        columns=[
            "payment_attempt_id",
            "order_id",
            "payment_start_time",
            "validation_time",
            "payment_result",
            "failure_reason",
            "payment_success_time",
        ],
    )


def save_payment_attempts(
    payment_attempts: pd.DataFrame,
    output_path: str | Path = "data/raw/payment_attempts.csv",
) -> None:
    """Save payment attempts to CSV."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payment_attempts.to_csv(output_path, index=False, encoding="utf-8-sig")


def _incident_dates(events: pd.DataFrame) -> set[pd.Timestamp]:
    dates: set[pd.Timestamp] = set()
    incidents = events.loc[events["event_type"] == "incident"]
    for event in incidents.itertuples(index=False):
        dates.update(pd.date_range(event.start_date, event.end_date).normalize())
    return dates


def _failure_reason(
    rng: np.random.Generator,
    is_incident_date: bool,
) -> str:
    if is_incident_date:
        probabilities = [0.05, 0.07, 0.85, 0.03]
    else:
        probabilities = [0.55, 0.25, 0.02, 0.18]
    return str(rng.choice(FAILURE_REASONS, p=probabilities))
