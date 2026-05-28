from __future__ import annotations

import streamlit as st

from dashboard.components.chart_card import render_chart_card
from dashboard.components.charts import anomaly_chart
from dashboard.components.insight_card import render_insight_card
from dashboard.components.kpi_card import render_kpi_card
from dashboard.services.anomaly_service import anomaly_alerts, detect_business_anomalies
from dashboard.services.metrics_service import get_filtered_dataset


def render_operations_analytics() -> None:
    data = get_filtered_dataset()
    anomalies = detect_business_anomalies(data)
    late_rate = (data["delivery_delay_days"].fillna(0) > 0).mean() * 100
    avg_delivery = data["delivery_days"].dropna().mean()

    a, b, c = st.columns(3)
    with a:
        render_kpi_card("Late Delivery Rate", f"{late_rate:.1f}%", -late_rate, icon="!", accent="amber")
    with b:
        render_kpi_card("Avg Delivery Time", f"{avg_delivery:.1f} days", icon="→", accent="cyan")
    with c:
        render_kpi_card("Detected Anomalies", str(int(anomalies["is_anomaly"].sum())), icon="◇", accent="red")

    render_chart_card("Business anomaly monitor", "Isolation Forest revenue and order surveillance", anomaly_chart(anomalies), height=520)

    st.markdown('<div class="panel-title">Monitoring Alerts</div>', unsafe_allow_html=True)
    alerts = anomaly_alerts(anomalies)
    if not alerts:
        st.success("No major recent anomalies detected.")
    for alert in alerts:
        render_insight_card(alert["title"], alert["body"], alert["recommendation"], "critical")
