from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


@st.cache_resource(show_spinner=False)
def get_engine() -> Engine:
    """Create a cached SQLAlchemy engine compatible with the existing ETL tables."""
    user = os.getenv("DB_USER", "postgres")
    password = quote_plus(os.getenv("DB_PASSWORD", "Dhru"))
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    name = os.getenv("DB_NAME", "ecommerce_analytics")
    url = os.getenv("DATABASE_URL") or f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{name}"
    return create_engine(url, pool_pre_ping=True)


def _read_sql(query: str) -> pd.DataFrame:
    engine = get_engine()
    with engine.connect() as conn:
        return pd.read_sql(text(query), conn)


@st.cache_data(ttl=900, show_spinner="Loading commerce intelligence dataset...")
def load_commerce_dataset() -> pd.DataFrame:
    """Load analytics-ready order facts from PostgreSQL, falling back to local Olist CSVs."""
    query = """
        SELECT
            o.order_id,
            o.customer_id,
            o.order_status,
            o.order_purchase_timestamp,
            o.order_approved_at,
            o.order_delivered_customer_date,
            o.order_estimated_delivery_date,
            c.customer_city,
            c.customer_state,
            oi.order_item_id,
            oi.product_id,
            oi.seller_id,
            oi.price,
            oi.freight_value,
            p.product_category_name,
            pay.payment_value,
            pay.payment_type,
            r.review_score,
            r.review_comment_message
        FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.customer_id
        LEFT JOIN order_items oi ON o.order_id = oi.order_id
        LEFT JOIN products p ON oi.product_id = p.product_id
        LEFT JOIN payments pay ON o.order_id = pay.order_id
        LEFT JOIN reviews r ON o.order_id = r.order_id
    """
    try:
        data = _read_sql(query)
    except Exception:
        data = _load_from_csv()
    return _prepare_dataset(data)


def _load_from_csv() -> pd.DataFrame:
    orders = pd.read_csv(RAW_DATA_DIR / "olist_orders_dataset.csv")
    customers = pd.read_csv(RAW_DATA_DIR / "olist_customers_dataset.csv")
    items = pd.read_csv(RAW_DATA_DIR / "olist_order_items_dataset.csv")
    products = pd.read_csv(RAW_DATA_DIR / "olist_products_dataset.csv")
    payments = pd.read_csv(RAW_DATA_DIR / "olist_order_payments_dataset.csv")
    reviews = pd.read_csv(RAW_DATA_DIR / "olist_order_reviews_dataset.csv")

    data = orders.merge(customers, on="customer_id", how="left")
    data = data.merge(items, on="order_id", how="left")
    data = data.merge(products, on="product_id", how="left")
    data = data.merge(payments, on="order_id", how="left")
    data = data.merge(reviews[["order_id", "review_score", "review_comment_message"]], on="order_id", how="left")
    return data


def _prepare_dataset(data: pd.DataFrame) -> pd.DataFrame:
    date_columns = [
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
        "order_approved_at",
    ]
    for column in date_columns:
        if column in data:
            data[column] = pd.to_datetime(data[column], errors="coerce")

    data["price"] = pd.to_numeric(data.get("price", 0), errors="coerce").fillna(0)
    data["freight_value"] = pd.to_numeric(data.get("freight_value", 0), errors="coerce").fillna(0)
    data["payment_value"] = pd.to_numeric(data.get("payment_value", 0), errors="coerce").fillna(0)
    data["review_score"] = pd.to_numeric(data.get("review_score", 0), errors="coerce").fillna(0)
    data["revenue"] = data["payment_value"].where(data["payment_value"] > 0, data["price"] + data["freight_value"])
    data["month"] = data["order_purchase_timestamp"].dt.to_period("M").dt.to_timestamp()
    data["delivery_days"] = (
        data["order_delivered_customer_date"] - data["order_purchase_timestamp"]
    ).dt.days
    data["delivery_delay_days"] = (
        data["order_delivered_customer_date"] - data["order_estimated_delivery_date"]
    ).dt.days
    return data.dropna(subset=["order_purchase_timestamp"])
