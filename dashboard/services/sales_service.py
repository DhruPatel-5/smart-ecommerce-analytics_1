from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st
from sqlalchemy import text

from dashboard.services.database import RAW_DATA_DIR, get_engine


@st.cache_data(ttl=900, show_spinner="Loading sales intelligence facts...")
def load_sales_facts() -> pd.DataFrame:
    """Load item-level sales facts from the PostgreSQL Olist tables."""
    query = """
        WITH payment_summary AS (
            SELECT
                order_id,
                SUM(payment_value) AS order_payment_value
            FROM payments
            GROUP BY order_id
        )
        SELECT
            o.order_id,
            o.customer_id,
            o.order_status,
            o.order_purchase_timestamp,
            c.customer_city,
            c.customer_state,
            oi.order_item_id,
            oi.product_id,
            oi.seller_id,
            oi.price,
            oi.freight_value,
            p.product_category_name,
            ps.order_payment_value
        FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.customer_id
        LEFT JOIN order_items oi ON o.order_id = oi.order_id
        LEFT JOIN products p ON oi.product_id = p.product_id
        LEFT JOIN payment_summary ps ON o.order_id = ps.order_id
    """
    try:
        with get_engine().connect() as conn:
            facts = pd.read_sql(text(query), conn)
    except Exception:
        facts = _load_sales_facts_from_csv(RAW_DATA_DIR)
    return _prepare_sales_facts(facts)


@st.cache_data(ttl=900, show_spinner=False)
def load_payment_facts() -> pd.DataFrame:
    query = """
        SELECT
            pay.order_id,
            pay.payment_type,
            pay.payment_installments,
            pay.payment_value,
            o.order_purchase_timestamp,
            c.customer_state
        FROM payments pay
        LEFT JOIN orders o ON pay.order_id = o.order_id
        LEFT JOIN customers c ON o.customer_id = c.customer_id
    """
    try:
        with get_engine().connect() as conn:
            payments = pd.read_sql(text(query), conn)
    except Exception:
        payments = _load_payment_facts_from_csv(RAW_DATA_DIR)
    payments["order_purchase_timestamp"] = pd.to_datetime(payments["order_purchase_timestamp"], errors="coerce")
    payments["payment_value"] = pd.to_numeric(payments["payment_value"], errors="coerce").fillna(0)
    payments["payment_type"] = payments["payment_type"].fillna("unknown")
    return payments.dropna(subset=["order_purchase_timestamp"])


def _load_sales_facts_from_csv(raw_dir: Path) -> pd.DataFrame:
    orders = pd.read_csv(raw_dir / "olist_orders_dataset.csv")
    customers = pd.read_csv(raw_dir / "olist_customers_dataset.csv")
    items = pd.read_csv(raw_dir / "olist_order_items_dataset.csv")
    products = pd.read_csv(raw_dir / "olist_products_dataset.csv")
    payments = pd.read_csv(raw_dir / "olist_order_payments_dataset.csv")
    payment_summary = payments.groupby("order_id", as_index=False)["payment_value"].sum()
    payment_summary = payment_summary.rename(columns={"payment_value": "order_payment_value"})
    facts = orders.merge(customers, on="customer_id", how="left")
    facts = facts.merge(items, on="order_id", how="left")
    facts = facts.merge(products, on="product_id", how="left")
    return facts.merge(payment_summary, on="order_id", how="left")


def _load_payment_facts_from_csv(raw_dir: Path) -> pd.DataFrame:
    payments = pd.read_csv(raw_dir / "olist_order_payments_dataset.csv")
    orders = pd.read_csv(raw_dir / "olist_orders_dataset.csv")
    customers = pd.read_csv(raw_dir / "olist_customers_dataset.csv")
    return payments.merge(orders[["order_id", "customer_id", "order_purchase_timestamp"]], on="order_id", how="left").merge(
        customers[["customer_id", "customer_state"]], on="customer_id", how="left"
    )


def _prepare_sales_facts(facts: pd.DataFrame) -> pd.DataFrame:
    facts["order_purchase_timestamp"] = pd.to_datetime(facts["order_purchase_timestamp"], errors="coerce")
    facts["price"] = pd.to_numeric(facts.get("price", 0), errors="coerce").fillna(0)
    facts["freight_value"] = pd.to_numeric(facts.get("freight_value", 0), errors="coerce").fillna(0)
    facts["order_payment_value"] = pd.to_numeric(facts.get("order_payment_value", 0), errors="coerce").fillna(0)
    facts["item_revenue"] = facts["price"] + facts["freight_value"]
    facts["product_category_name"] = facts["product_category_name"].fillna("unknown")
    facts["customer_state"] = facts["customer_state"].fillna("unknown")
    facts["order_status"] = facts["order_status"].fillna("unknown")
    facts["month"] = facts["order_purchase_timestamp"].dt.to_period("M").dt.to_timestamp()
    facts["date"] = facts["order_purchase_timestamp"].dt.date
    facts["weekday"] = facts["order_purchase_timestamp"].dt.day_name()
    return facts.dropna(subset=["order_purchase_timestamp"])


def get_sales_filter_options() -> dict[str, Any]:
    facts = load_sales_facts()
    categories = facts.groupby("product_category_name")["item_revenue"].sum().sort_values(ascending=False).index.tolist()
    return {
        "min_date": facts["order_purchase_timestamp"].min().date(),
        "max_date": facts["order_purchase_timestamp"].max().date(),
        "categories": categories,
        "states": sorted(facts["customer_state"].dropna().unique().tolist()),
    }


@st.cache_data(ttl=900, show_spinner=False)
def get_filtered_sales_data(
    start_date,
    end_date,
    categories: tuple[str, ...] = (),
    states: tuple[str, ...] = (),
) -> tuple[pd.DataFrame, pd.DataFrame]:
    facts = load_sales_facts()
    payments = load_payment_facts()

    facts = facts[(facts["order_purchase_timestamp"].dt.date >= start_date) & (facts["order_purchase_timestamp"].dt.date <= end_date)]
    if categories:
        facts = facts[facts["product_category_name"].isin(categories)]
    if states:
        facts = facts[facts["customer_state"].isin(states)]

    order_ids = facts["order_id"].dropna().unique().tolist()
    payments = payments[payments["order_id"].isin(order_ids)]
    return facts, payments


def calculate_sales_kpis(facts: pd.DataFrame) -> dict[str, float]:
    monthly = _comparison_months(facts, monthly_revenue(facts))
    latest = monthly.tail(1)
    previous = monthly.tail(2).head(1)

    def delta(column: str) -> float:
        if latest.empty or previous.empty or float(previous[column].iloc[0]) == 0:
            return 0.0
        return ((float(latest[column].iloc[0]) - float(previous[column].iloc[0])) / float(previous[column].iloc[0])) * 100

    revenue = float(facts["item_revenue"].sum())
    orders = float(facts["order_id"].nunique())
    return {
        "revenue": revenue,
        "revenue_growth": delta("revenue"),
        "orders": orders,
        "order_growth": delta("orders"),
        "aov": revenue / orders if orders else 0.0,
        "aov_growth": delta("aov"),
        "items": float(facts["order_item_id"].count()),
        "item_growth": delta("items"),
    }


def _comparison_months(facts: pd.DataFrame, monthly: pd.DataFrame) -> pd.DataFrame:
    if monthly.empty:
        return monthly
    median_orders = monthly.loc[monthly["orders"] > 0, "orders"].median()
    if pd.notna(median_orders) and median_orders > 0:
        stable = monthly[(monthly["orders"] >= median_orders * 0.35) & (monthly["revenue"] > 0)]
        if len(stable) >= 2:
            monthly = stable
    max_date = facts["order_purchase_timestamp"].max()
    latest_month = max_date.to_period("M").to_timestamp()
    if max_date.day < 25 and len(monthly) > 1:
        complete = monthly[monthly["month"] < latest_month]
        if len(complete) >= 1:
            return complete
    return monthly


def monthly_revenue(facts: pd.DataFrame) -> pd.DataFrame:
    monthly = (
        facts.groupby("month")
        .agg(revenue=("item_revenue", "sum"), orders=("order_id", "nunique"), items=("order_item_id", "count"))
        .reset_index()
        .sort_values("month")
    )
    monthly["aov"] = monthly["revenue"] / monthly["orders"].replace(0, pd.NA)
    monthly["revenue_growth"] = monthly["revenue"].pct_change().fillna(0) * 100
    return monthly.fillna(0)


def daily_order_trend(facts: pd.DataFrame) -> pd.DataFrame:
    daily = (
        facts.groupby("date")
        .agg(revenue=("item_revenue", "sum"), orders=("order_id", "nunique"), items=("order_item_id", "count"))
        .reset_index()
        .sort_values("date")
    )
    daily["date"] = pd.to_datetime(daily["date"])
    daily["rolling_orders"] = daily["orders"].rolling(7, min_periods=1).mean()
    return daily


def category_performance(facts: pd.DataFrame, limit: int = 12) -> pd.DataFrame:
    category = (
        facts.groupby("product_category_name")
        .agg(revenue=("item_revenue", "sum"), orders=("order_id", "nunique"), items=("order_item_id", "count"))
        .reset_index()
        .sort_values("revenue", ascending=False)
        .head(limit)
    )
    total = category["revenue"].sum()
    category["share"] = (category["revenue"] / total * 100) if total else 0
    return category


def revenue_heatmap(facts: pd.DataFrame) -> pd.DataFrame:
    heatmap = facts.pivot_table(
        index="weekday",
        columns=facts["order_purchase_timestamp"].dt.hour,
        values="item_revenue",
        aggfunc="sum",
        fill_value=0,
    )
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return heatmap.reindex(order).fillna(0)


def order_status_mix(facts: pd.DataFrame) -> pd.DataFrame:
    return (
        facts.groupby("order_status")
        .agg(orders=("order_id", "nunique"), revenue=("item_revenue", "sum"))
        .reset_index()
        .sort_values("orders", ascending=False)
    )


def payment_method_mix(payments: pd.DataFrame) -> pd.DataFrame:
    return (
        payments.groupby("payment_type")
        .agg(revenue=("payment_value", "sum"), payments=("order_id", "count"))
        .reset_index()
        .sort_values("revenue", ascending=False)
    )


def revenue_anomalies(facts: pd.DataFrame) -> pd.DataFrame:
    daily = daily_order_trend(facts)
    if daily.empty:
        daily["is_anomaly"] = False
        daily["anomaly_direction"] = "normal"
        return daily
    rolling = daily["revenue"].rolling(14, min_periods=4)
    baseline = rolling.median().bfill().fillna(daily["revenue"].median())
    spread = (daily["revenue"] - baseline).abs().rolling(14, min_periods=4).median().bfill()
    spread = spread.replace(0, daily["revenue"].std() or 1)
    daily["anomaly_score"] = (daily["revenue"] - baseline) / spread
    daily["is_anomaly"] = daily["anomaly_score"].abs() >= 3
    daily["anomaly_direction"] = "normal"
    daily.loc[daily["is_anomaly"] & (daily["anomaly_score"] > 0), "anomaly_direction"] = "spike"
    daily.loc[daily["is_anomaly"] & (daily["anomaly_score"] < 0), "anomaly_direction"] = "drop"
    return daily
