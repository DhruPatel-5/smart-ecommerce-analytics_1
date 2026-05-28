from __future__ import annotations

import pandas as pd
import streamlit as st

try:
    from sklearn.ensemble import IsolationForest
except Exception:  # pragma: no cover - statistical fallback for lean environments
    IsolationForest = None


@st.cache_data(ttl=1800, show_spinner="Monitoring anomalies...")
def detect_business_anomalies(data: pd.DataFrame) -> pd.DataFrame:
    daily = (
        data.set_index("order_purchase_timestamp")
        .resample("D")
        .agg(revenue=("revenue", "sum"), orders=("order_id", "nunique"))
        .fillna(0)
        .reset_index()
    )
    if len(daily) < 14:
        daily["is_anomaly"] = False
        daily["anomaly_type"] = "Normal"
        return daily

    if IsolationForest is None:
        revenue_z = _robust_zscore(daily["revenue"])
        orders_z = _robust_zscore(daily["orders"])
        daily["is_anomaly"] = (revenue_z.abs() > 3.5) | (orders_z.abs() > 3.5)
    else:
        model = IsolationForest(contamination=0.035, random_state=42)
        daily["score"] = model.fit_predict(daily[["revenue", "orders"]])
        daily["is_anomaly"] = daily["score"].eq(-1)
    revenue_median = daily["revenue"].median()
    daily["anomaly_type"] = "Normal"
    daily.loc[daily["is_anomaly"] & (daily["revenue"] > revenue_median), "anomaly_type"] = "Revenue spike"
    daily.loc[daily["is_anomaly"] & (daily["revenue"] <= revenue_median), "anomaly_type"] = "Revenue drop"
    return daily


def _robust_zscore(series: pd.Series) -> pd.Series:
    median = series.median()
    mad = (series - median).abs().median()
    if mad == 0:
        return series * 0
    return 0.6745 * (series - median) / mad


def anomaly_alerts(anomalies: pd.DataFrame, limit: int = 4) -> list[dict[str, str]]:
    recent = anomalies[anomalies["is_anomaly"]].sort_values("order_purchase_timestamp", ascending=False).head(limit)
    alerts = []
    for _, row in recent.iterrows():
        alerts.append(
            {
                "title": row["anomaly_type"],
                "body": f"{row['order_purchase_timestamp']:%d %b %Y}: R$ {row['revenue']:,.0f} across {int(row['orders'])} orders.",
                "recommendation": "Review marketing campaigns, payment mix, stockouts, and logistics events for this period.",
            }
        )
    return alerts
