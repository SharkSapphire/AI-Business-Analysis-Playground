"""Generate order-linked user funnel events."""

from pathlib import Path

import numpy as np
import pandas as pd


CHANNELS = [
    "自然流量",
    "信息流广告",
    "小红书",
    "抖音",
    "朋友推荐",
    "搜索引擎",
]
CHANNEL_PROBABILITIES = [0.25, 0.22, 0.15, 0.18, 0.10, 0.10]


def generate_funnel_events(
    orders: pd.DataFrame,
    payment_attempts: pd.DataFrame,
    seed: int = 46,
) -> pd.DataFrame:
    """Return browse-to-payment events for each confirmed order session."""

    required = {"order_id", "user_id", "product_id", "order_time"}
    missing = required - set(orders.columns)
    if missing:
        raise KeyError(f"orders missing required columns: {sorted(missing)}")

    rng = np.random.default_rng(seed)
    context = orders[
        ["order_id", "user_id", "product_id", "order_time"]
    ].copy()
    context["order_time"] = pd.to_datetime(context["order_time"])
    context["session_id"] = context["order_id"].map(
        lambda value: f"S{order_number(value):09d}"
    )
    context["channel"] = rng.choice(
        CHANNELS,
        size=len(context),
        p=CHANNEL_PROBABILITIES,
    )
    context["campaign_id"] = context["channel"].map(
        lambda value: "" if value == "自然流量" else f"C-{value}"
    )

    browse_time = context["order_time"] - pd.to_timedelta(
        rng.integers(15, 121, len(context)),
        unit="m",
    )
    click_time = browse_time + pd.to_timedelta(
        rng.integers(1, 8, len(context)),
        unit="m",
    )
    path_time = click_time + pd.to_timedelta(
        rng.integers(1, 12, len(context)),
        unit="m",
    )
    purchase_path = rng.choice(
        ["add_to_cart", "buy_now"],
        size=len(context),
        p=[0.68, 0.32],
    )

    frames = [
        _base_event_frame(context, "browse", browse_time),
        _base_event_frame(context, "product_click", click_time),
        _base_event_frame(context, purchase_path, path_time),
        _base_event_frame(context, "confirm_order", context["order_time"]),
    ]

    attempt_context = payment_attempts.merge(
        context[
            [
                "order_id",
                "user_id",
                "product_id",
                "session_id",
                "channel",
                "campaign_id",
            ]
        ],
        on="order_id",
        how="left",
        validate="many_to_one",
    )
    frames.append(
        _attempt_event_frame(
            attempt_context,
            "payment_start",
            "payment_start_time",
        )
    )
    success_attempts = attempt_context.loc[
        attempt_context["payment_result"] == "success"
    ]
    frames.append(
        _attempt_event_frame(
            success_attempts,
            "payment_success",
            "payment_success_time",
        )
    )

    events = pd.concat(frames, ignore_index=True)
    events = events.sort_values(["event_time", "order_id"], ignore_index=True)
    events.insert(
        0,
        "event_id",
        [f"FE{i:010d}" for i in range(1, len(events) + 1)],
    )
    return events[
        [
            "event_id",
            "user_id",
            "session_id",
            "event_time",
            "event_name",
            "product_id",
            "order_id",
            "channel",
            "campaign_id",
        ]
    ]


def save_funnel_events(
    funnel_events: pd.DataFrame,
    output_path: str | Path = "data/raw/funnel_events.csv",
) -> None:
    """Save funnel events to CSV."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    funnel_events.to_csv(output_path, index=False, encoding="utf-8-sig")


def order_number(order_id: str) -> int:
    return int(str(order_id).removeprefix("O"))


def _base_event_frame(
    context: pd.DataFrame,
    event_name: str | np.ndarray,
    event_time: pd.Series,
) -> pd.DataFrame:
    frame = context[
        [
            "user_id",
            "session_id",
            "product_id",
            "order_id",
            "channel",
            "campaign_id",
        ]
    ].copy()
    frame["event_time"] = event_time.to_numpy()
    frame["event_name"] = event_name
    return frame


def _attempt_event_frame(
    attempt_context: pd.DataFrame,
    event_name: str,
    time_column: str,
) -> pd.DataFrame:
    frame = attempt_context[
        [
            "user_id",
            "session_id",
            "product_id",
            "order_id",
            "channel",
            "campaign_id",
            time_column,
        ]
    ].copy()
    frame = frame.rename(columns={time_column: "event_time"})
    frame["event_name"] = event_name
    return frame
