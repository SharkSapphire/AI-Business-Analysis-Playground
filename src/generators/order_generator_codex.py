"""Generate deterministic simulated order data.

The generated orders are linked to user and product IDs but do not require
attributes beyond the identifier columns.
"""

from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd

from src.generators.product_generator import generate_products
from src.generators.business_event_generator import event_factors


DEFAULT_SEED = 42


def generate_orders(
    users: pd.DataFrame | Sequence[str],
    n_orders: int = 30_000,
    seed: int = DEFAULT_SEED,
    products: pd.DataFrame | Sequence[str] | None = None,
    calendar: pd.DataFrame | None = None,
    events: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Return a deterministic simulated order dataset.

    Args:
        users: A DataFrame with a ``user_id`` column, or a sequence of user IDs.
        n_orders: Number of orders to generate.
        seed: Seed used by NumPy's random generator for reproducible output.
        products: A DataFrame with a ``product_id`` column, or a sequence of
            product IDs. Uses the fixed product catalog when omitted.
        calendar: Optional calendar containing a ``date`` column. When supplied,
            order dates are sampled from its simulation window.
        events: Optional business events used to weight order volume and refunds.

    Returns:
        A pandas DataFrame with order-level records and the requested columns.

    Raises:
        ValueError: If ``n_orders`` is negative or required IDs are missing.
        KeyError: If an input DataFrame does not contain its required ID column.
    """

    if n_orders < 0:
        msg = "n_orders must be greater than or equal to 0."
        raise ValueError(msg)

    user_ids = _extract_user_ids(users)
    product_data = generate_products() if products is None else products
    product_ids = _extract_product_ids(product_data)
    if len(user_ids) == 0 and n_orders > 0:
        msg = "users must contain at least one user_id when n_orders is greater than 0."
        raise ValueError(msg)
    if len(product_ids) == 0 and n_orders > 0:
        msg = "products must contain at least one product_id when n_orders is greater than 0."
        raise ValueError(msg)

    rng = np.random.default_rng(seed)
    order_time = _generate_order_times(rng, n_orders, calendar, events)
    selected_products = rng.choice(product_ids, size=n_orders)
    amount = _generate_amounts(rng, selected_products, product_data)
    discount_rate = rng.choice(
        [0.00, 0.05, 0.10, 0.15, 0.20, 0.30],
        size=n_orders,
        p=[0.50, 0.16, 0.14, 0.10, 0.07, 0.03],
    )
    discount = np.minimum((amount * discount_rate).round(2), amount)
    payment_amount = (amount - discount).round(2)

    payment_status = _generate_payment_statuses(rng, order_time, events)

    orders = pd.DataFrame(
        {
            "user_id": rng.choice(user_ids, size=n_orders),
            "order_id": [f"O{i:08d}" for i in range(1, n_orders + 1)],
            "product_id": selected_products,
            "order_time": order_time,
            "amount": amount,
            "discount": discount,
            "payment_amount": payment_amount,
            "payment_status": payment_status,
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


def _extract_product_ids(products: pd.DataFrame | Sequence[str]) -> np.ndarray:
    """Normalize supported product inputs to a one-dimensional array of IDs."""

    if isinstance(products, pd.DataFrame):
        if "product_id" not in products.columns:
            msg = "products DataFrame must contain a product_id column."
            raise KeyError(msg)
        return products["product_id"].dropna().astype(str).to_numpy()

    return pd.Series(products, dtype="string").dropna().astype(str).to_numpy()


def _generate_order_times(
    rng: np.random.Generator,
    n_orders: int,
    calendar: pd.DataFrame | None = None,
    events: pd.DataFrame | None = None,
) -> pd.Series:
    """Generate deterministic order timestamps within the simulation window."""

    dates = (
        pd.to_datetime(calendar["date"])
        if calendar is not None
        else pd.date_range("2024-01-01", "2025-12-31", freq="D")
    )
    weights = np.ones(len(dates), dtype=float)
    weights *= np.where(pd.Series(dates).dt.weekday >= 5, 1.12, 1.0)
    if events is not None:
        weights *= event_factors(pd.Series(dates), events)["order_multiplier"].to_numpy()
    sampled_dates = rng.choice(pd.DatetimeIndex(dates), size=n_orders, p=weights / weights.sum())
    seconds = rng.integers(0, 24 * 60 * 60, size=n_orders)
    return pd.Series(sampled_dates + pd.to_timedelta(seconds, unit="s")).sort_values(ignore_index=True)


def _generate_amounts(
    rng: np.random.Generator,
    product_ids: np.ndarray,
    products: pd.DataFrame | Sequence[str],
) -> np.ndarray:
    """Generate order amounts from catalog prices when prices are available."""

    if isinstance(products, pd.DataFrame) and {"product_id", "price"}.issubset(products.columns):
        price_by_product = products.set_index("product_id")["price"]
        base_price = pd.Series(product_ids).map(price_by_product).astype(float).to_numpy()
        quantity = rng.choice([1, 2, 3], size=len(product_ids), p=[0.82, 0.15, 0.03])
        return (base_price * quantity).round(2)
    return rng.lognormal(mean=4.35, sigma=0.65, size=len(product_ids)).round(2)


def _generate_payment_statuses(
    rng: np.random.Generator,
    order_time: pd.Series,
    events: pd.DataFrame | None,
) -> np.ndarray:
    """Generate payment outcomes, with incidents reducing payment success."""

    n_orders = len(order_time)
    pending_probability = np.full(n_orders, 0.05)
    failed_probability = np.full(n_orders, 0.04)
    if events is not None and n_orders:
        conversion_multiplier = event_factors(
            order_time.dt.normalize(),
            events,
        )["conversion_multiplier"].to_numpy()
        failed_probability += np.clip(1 - conversion_multiplier, 0, 1) * 0.86

    random_value = rng.random(n_orders)
    payment_status = np.full(n_orders, "paid", dtype=object)
    payment_status[random_value < pending_probability] = "pending"
    failed_mask = (random_value >= pending_probability) & (
        random_value < pending_probability + failed_probability
    )
    payment_status[failed_mask] = "failed"
    return payment_status
