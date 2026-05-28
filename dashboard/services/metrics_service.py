from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.services.database import load_commerce_dataset


@st.cache_data(ttl=900, show_spinner=False)
def get_filtered_dataset(start_date=None, end_date=None, states: tuple[str, ...] = ()) -> pd.DataFrame:
    data = load_commerce_dataset().copy()
    if start_date:
        data = data[data["order_purchase_timestamp"].dt.date >= start_date]
    if end_date:
        data = data[data["order_purchase_timestamp"].dt.date <= end_date]
    if states:
        data = data[data["customer_state"].isin(states)]
    return data


def get_filter_options() -> tuple[pd.Timestamp, pd.Timestamp, list[str]]:
    data = load_commerce_dataset()
    states = sorted(data["customer_state"].dropna().unique().tolist())
    return data["order_purchase_timestamp"].min(), data["order_purchase_timestamp"].max(), states


def calculate_executive_metrics(data: pd.DataFrame) -> dict[str, float]:
    monthly = monthly_business_metrics(data)
    latest = monthly.tail(1)
    previous = monthly.tail(2).head(1)

    def delta(column: str) -> float:
        if latest.empty or previous.empty or previous[column].iloc[0] == 0:
            return 0.0
        return ((latest[column].iloc[0] - previous[column].iloc[0]) / previous[column].iloc[0]) * 100

    delivered = data[data["order_status"].eq("delivered")] if "order_status" in data else data
    return {
        "total_revenue": float(data["revenue"].sum()),
        "revenue_delta": delta("revenue"),
        "orders": float(data["order_id"].nunique()),
        "orders_delta": delta("orders"),
        "customers": float(data["customer_id"].nunique()),
        "customers_delta": delta("customers"),
        "avg_order_value": float(data.groupby("order_id")["revenue"].sum().mean()),
        "aov_delta": delta("aov"),
        "avg_delivery_days": float(delivered["delivery_days"].dropna().mean() or 0),
        "review_score": float(data["review_score"].replace(0, pd.NA).dropna().mean() or 0),
    }


@st.cache_data(ttl=900, show_spinner=False)
def monthly_business_metrics(data: pd.DataFrame) -> pd.DataFrame:
    monthly = (
        data.groupby("month")
        .agg(
            revenue=("revenue", "sum"),
            orders=("order_id", "nunique"),
            customers=("customer_id", "nunique"),
            avg_review=("review_score", "mean"),
            avg_delivery=("delivery_days", "mean"),
        )
        .reset_index()
        .sort_values("month")
    )
    monthly["aov"] = monthly["revenue"] / monthly["orders"].replace(0, pd.NA)
    return monthly.fillna(0)


def category_revenue(data: pd.DataFrame, limit: int = 10) -> pd.DataFrame:
    category = (
        data.assign(product_category_name=data["product_category_name"].fillna("unknown"))
        .groupby("product_category_name", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
        .head(limit)
    )
    return category


def state_revenue(data: pd.DataFrame, limit: int = 12) -> pd.DataFrame:
    return (
        data.dropna(subset=["customer_state"])
        .groupby("customer_state", as_index=False)
        .agg(revenue=("revenue", "sum"), orders=("order_id", "nunique"))
        .sort_values("revenue", ascending=False)
        .head(limit)
    )
