"""Generate and validate all datasets required by the analytics playground."""

from src.generators.business_event_generator import generate_business_events, save_business_events
from src.generators.calendar_generator import generate_calendar, save_calendar
from src.generators.daily_kpi_generator import generate_daily_kpi, save_daily_kpi
from src.generators.funnel_event_generator import generate_funnel_events, save_funnel_events
from src.generators.marketing_generator import generate_marketing, save_marketing
from src.generators.order_attribution_generator import (
    generate_order_attribution,
    save_order_attribution,
)
from src.generators.order_generator_codex import generate_orders, save_orders
from src.generators.payment_attempt_generator import (
    generate_payment_attempts,
    save_payment_attempts,
)
from src.generators.product_generator import generate_products, save_products
from src.generators.refund_generator import generate_refunds, save_refunds
from src.generators.traffic_generator import generate_traffic, save_traffic
from src.generators.user_generator import generate_users, save_users


def generate_all() -> dict[str, object]:
    """Generate, save, and return every source and processed dataset."""

    users = generate_users()
    products = generate_products()
    calendar = generate_calendar()
    events = generate_business_events()
    traffic = generate_traffic(calendar, events)
    marketing = generate_marketing(traffic, events)
    orders = generate_orders(
        users,
        n_orders=120_000,
        products=products,
        calendar=calendar,
        events=events,
    )
    payment_attempts = generate_payment_attempts(orders, events)
    refunds = generate_refunds(orders, events)
    funnel_events = generate_funnel_events(orders, payment_attempts)
    order_attribution = generate_order_attribution(
        orders,
        funnel_events,
        refunds,
    )
    daily_kpi = generate_daily_kpi(
        calendar,
        users,
        orders,
        traffic,
        marketing,
        events,
        payment_attempts,
        refunds,
        order_attribution,
    )

    save_users(users)
    save_products(products)
    save_calendar(calendar)
    save_business_events(events)
    save_traffic(traffic)
    save_marketing(marketing)
    save_orders(orders)
    save_payment_attempts(payment_attempts)
    save_refunds(refunds)
    save_funnel_events(funnel_events)
    save_order_attribution(order_attribution)
    save_daily_kpi(daily_kpi)

    datasets = {
        "users": users,
        "products": products,
        "calendar": calendar,
        "business_events": events,
        "traffic": traffic,
        "marketing": marketing,
        "orders": orders,
        "payment_attempts": payment_attempts,
        "refunds": refunds,
        "funnel_events": funnel_events,
        "order_attribution": order_attribution,
        "daily_kpi": daily_kpi,
    }
    validate_datasets(datasets)
    return datasets


def validate_datasets(datasets: dict[str, object]) -> None:
    """Raise an assertion error when core data integrity rules fail."""

    users = datasets["users"]
    products = datasets["products"]
    orders = datasets["orders"]
    payment_attempts = datasets["payment_attempts"]
    refunds = datasets["refunds"]
    funnel_events = datasets["funnel_events"]
    order_attribution = datasets["order_attribution"]
    daily_kpi = datasets["daily_kpi"]
    assert users["user_id"].is_unique
    assert products["product_id"].is_unique
    assert orders["order_id"].is_unique
    assert set(orders["user_id"]) <= set(users["user_id"])
    assert set(orders["product_id"]) <= set(products["product_id"])
    assert payment_attempts["payment_attempt_id"].is_unique
    assert set(payment_attempts["order_id"]) <= set(orders["order_id"])
    assert refunds["refund_id"].is_unique
    assert refunds["order_id"].is_unique
    assert set(refunds["order_id"]) <= set(orders["order_id"])
    assert funnel_events["event_id"].is_unique
    assert set(funnel_events["order_id"]) <= set(orders["order_id"])
    assert order_attribution["order_id"].is_unique
    assert set(order_attribution["order_id"]) <= set(orders["order_id"])
    approved_refunds = refunds.loc[refunds["refund_status"] == "approved"]
    assert (approved_refunds["refund_amount"] > 0).all()
    assert len(daily_kpi) == len(datasets["calendar"])
    assert (orders["payment_amount"] >= 0).all()


if __name__ == "__main__":
    generated = generate_all()
    for name, dataset in generated.items():
        print(f"{name}: {len(dataset):,} rows")
