from __future__ import annotations

import streamlit as st

from dashboard.components.chart_card import render_chart_card
from dashboard.components.charts import segmentation_scatter
from dashboard.components.kpi_card import render_kpi_card
from dashboard.services.metrics_service import get_filtered_dataset
from dashboard.services.segmentation_service import segment_customers
from dashboard.utils.formatters import compact_number, currency_brl


def render_customer_intelligence() -> None:
    data = get_filtered_dataset()
    segments = segment_customers(data)

    summary = segments.groupby("segment").agg(customers=("customer_id", "nunique"), spend=("total_spend", "sum")).reset_index()
    premium = summary.sort_values("spend", ascending=False).head(1)

    c1, c2, c3 = st.columns(3)
    with c1:
        render_kpi_card("Segmented Customers", compact_number(len(segments)), icon="◎", accent="cyan")
    with c2:
        render_kpi_card("Premium Revenue", currency_brl(float(premium["spend"].iloc[0]) if not premium.empty else 0), icon="◆", accent="violet")
    with c3:
        render_kpi_card("Avg Frequency", f"{segments['orders'].mean():.2f} orders", icon="#", accent="green")

    render_chart_card("Customer segmentation map", "KMeans clusters projected with PCA", segmentation_scatter(segments), height=540)

    st.markdown('<div class="panel-title">Segment Strategy</div>', unsafe_allow_html=True)
    cols = st.columns(min(4, max(1, len(summary))))
    for index, row in summary.iterrows():
        with cols[index % len(cols)]:
            st.markdown(
                f"""
                <article class="mini-card">
                    <span>{row['segment']}</span>
                    <strong>{compact_number(row['customers'])}</strong>
                    <p>{currency_brl(row['spend'])} lifetime value</p>
                </article>
                """,
                unsafe_allow_html=True,
            )
