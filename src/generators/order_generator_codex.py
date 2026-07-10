"""Generate deterministic simulated order data.

The generated orders are linked to user IDs but do not require any user
attributes beyond the identifier column.
"""

from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd


DEFAULT_SEED = 42


def generate_orders(
    users: pd.DataFrame | Sequence[str],
    n_orders: int = 30_000,
    seed: int = DEFAULT_SEED,
) -> pd.DataFrame:
    """Return a deterministic simulated order dataset.

    Args:
        users: A DataFrame with a ``user_id`` column, or a sequence of user IDs.
        n_orders: Number of orders to generate.
        seed: Seed used by NumPy's random generator for reproducible output.

    Returns:
        A pandas DataFrame with order-level records and the requested columns.

    Raises:
        ValueError: If ``n_orders`` is negative or no user IDs are provided.
        KeyError: If a users DataFrame does not contain ``user_id``.
    """

    if n_orders < 0:
        msg = "n_orders must be greater than or equal to 0."
        raise ValueError(msg)

    user_ids = _extract_user_ids(users)
    if len(user_ids) == 0 and n_orders > 0:
        msg = "users must contain at least one user_id when n_orders is greater than 0."
        raise ValueError(msg)

    rng = np.random.default_rng(seed)
    order_time = _generate_order_times(rng, n_orders)
    amount = rng.lognormal(mean=4.35, sigma=0.65, size=n_orders).round(2)
    discount_rate = rng.choice(
        [0.00, 0.05, 0.10, 0.15, 0.20, 0.30],
        size=n_orders,
        p=[0.50, 0.16, 0.14, 0.10, 0.07, 0.03],
    )
    discount = np.minimum((amount * discount_rate).round(2), amount)
    payment_amount = (amount - discount).round(2)

    orders = pd.DataFrame(
        {
            "user_id": rng.choice(user_ids, size=n_orders),
            "order_id": [f"O{i:08d}" for i in range(1, n_orders + 1)],
            "product_id": rng.choice(
                [f"P{i:04d}" for i in range(1, 501)],
                size=n_orders,
            ),
            "order_time": order_time,
            "amount": amount,
            "discount": discount,
            "payment_amount": payment_amount,
            "payment_status": rng.choice(
                ["paid", "pending", "failed", "refunded"],
                size=n_orders,
                p=[0.86, 0.06, 0.05, 0.03],
            ),
            "return_flag": rng.choice([0, 1], size=n_orders, p=[0.92, 0.08]),
        }
    )

    return orders[
        [
            "user_id",
            "order_id",
            "product_id",
            "order_time",
            "amount",
            "discount",
            "payment_amount",
            "payment_status",
            "return_flag",
        ]
    ]


def save_orders(orders: pd.DataFrame, output_path: str | Path = "data/raw/orders.csv") -> None:
    """Save generated order data to a CSV file.

    Args:
        orders: Order data returned by ``generate_orders``.
        output_path: Destination CSV path. Parent directories are created when needed.
    """

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    orders.to_csv(output_path, index=False, encoding="utf-8-sig")


def _extract_user_ids(users: pd.DataFrame | Sequence[str]) -> np.ndarray:
    """Normalize supported user inputs to a one-dimensional array of user IDs."""

    if isinstance(users, pd.DataFrame):
        if "user_id" not in users.columns:
            msg = "users DataFrame must contain a user_id column."
            raise KeyError(msg)
        return users["user_id"].dropna().astype(str).to_numpy()

    return pd.Series(users, dtype="string").dropna().astype(str).to_numpy()


def _generate_order_times(rng: np.random.Generator, n_orders: int) -> pd.Series:
    """Generate deterministic order timestamps within the simulation window."""

    start = pd.Timestamp("2024-01-01 00:00:00")
    end = pd.Timestamp("2025-12-31 23:59:59")
    seconds_range = int((end - start).total_seconds())
    offsets = rng.integers(0, seconds_range + 1, size=n_orders)
    return pd.Series(start + pd.to_timedelta(offsets, unit="s")).sort_values(
        ignore_index=True
    )
