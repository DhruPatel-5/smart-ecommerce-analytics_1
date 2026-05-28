from __future__ import annotations

import pandas as pd
import streamlit as st

try:
    from sklearn.cluster import KMeans
    from sklearn.decomposition import PCA
    from sklearn.preprocessing import StandardScaler
except Exception:  # pragma: no cover - keeps the app usable before sklearn is installed
    KMeans = None
    PCA = None
    StandardScaler = None


@st.cache_data(ttl=3600, show_spinner="Segmenting customers with KMeans...")
def segment_customers(data: pd.DataFrame, clusters: int = 4) -> pd.DataFrame:
    customer = (
        data.groupby("customer_id")
        .agg(
            total_spend=("revenue", "sum"),
            orders=("order_id", "nunique"),
            avg_order_value=("revenue", "mean"),
            avg_review=("review_score", "mean"),
            avg_delivery_days=("delivery_days", "mean"),
        )
        .fillna(0)
        .reset_index()
    )
    if len(customer) < clusters or KMeans is None or PCA is None or StandardScaler is None:
        return _fallback_segments(customer)

    features = ["total_spend", "orders", "avg_order_value", "avg_review", "avg_delivery_days"]
    scaled = StandardScaler().fit_transform(customer[features])
    model = KMeans(n_clusters=clusters, random_state=42, n_init=10)
    customer["cluster"] = model.fit_predict(scaled)
    customer[["x", "y"]] = PCA(n_components=2, random_state=42).fit_transform(scaled)
    customer["segment"] = _label_segments(customer)
    return customer


def _fallback_segments(customer: pd.DataFrame) -> pd.DataFrame:
    spend_rank = customer["total_spend"].rank(pct=True)
    order_rank = customer["orders"].rank(pct=True)
    customer["segment"] = "Growth Segment"
    customer.loc[spend_rank >= 0.85, "segment"] = "Premium Customers"
    customer.loc[(order_rank >= 0.85) & (spend_rank < 0.85), "segment"] = "Frequent Buyers"
    customer.loc[(spend_rank <= 0.35) & (order_rank <= 0.55), "segment"] = "Low-Value Customers"
    customer["x"] = customer["total_spend"]
    customer["y"] = customer["orders"]
    return customer


def _label_segments(customer: pd.DataFrame) -> pd.Series:
    cluster_stats = customer.groupby("cluster").agg(total_spend=("total_spend", "mean"), orders=("orders", "mean"))
    ranked_spend = cluster_stats["total_spend"].rank(method="first")
    ranked_orders = cluster_stats["orders"].rank(method="first")
    labels = {}
    for cluster_id in cluster_stats.index:
        if ranked_spend.loc[cluster_id] == ranked_spend.max():
            labels[cluster_id] = "Premium Customers"
        elif ranked_orders.loc[cluster_id] == ranked_orders.max():
            labels[cluster_id] = "Frequent Buyers"
        elif ranked_spend.loc[cluster_id] == ranked_spend.min():
            labels[cluster_id] = "Low-Value Customers"
        else:
            labels[cluster_id] = "Growth Segment"
    return customer["cluster"].map(labels)
