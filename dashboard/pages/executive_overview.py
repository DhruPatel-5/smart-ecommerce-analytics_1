from __future__ import annotations

import streamlit as st

from dashboard.components.chart_card import render_chart_card
from dashboard.components.charts import category_bar_chart, revenue_trend_chart, state_revenue_chart
from dashboard.components.insight_card import render_insight_card
from dashboard.components.kpi_card import render_kpi_card
from dashboard.services.insights_service import generate_business_insights
from dashboard.services.metrics_service import (
    calculate_executive_metrics,
    category_revenue,
    get_filter_options,
    get_filtered_dataset,
    monthly_business_metrics,
    state_revenue,
)
from dashboard.utils.formatters import compact_number, currency_brl


def render_executive_overview() -> None:
    min_date, max_date, states = get_filter_options()
    with st.container(border=False):
        f1, f2, f3 = st.columns([1.15, 1.15, 2])
        start_date = f1.date_input("Start date", min_date.date(), min_value=min_date.date(), max_value=max_date.date())
        end_date = f2.date_input("End date", max_date.date(), min_value=min_date.date(), max_value=max_date.date())
        selected_states = f3.multiselect("Markets", states, default=[])

    data = get_filtered_dataset(start_date, end_date, tuple(selected_states))
    metrics = calculate_executive_metrics(data)
    monthly = monthly_business_metrics(data)

    st.markdown(
        """
        <section class="hero-panel">
            <div>
                <p class="eyebrow">Executive cockpit</p>
                <h2>Commerce performance, AI signals, and operating health in one view.</h2>
            </div>
            <div class="hero-panel__meta">
                <span>Live revenue intelligence</span>
                <strong>Monthly comparison enabled</strong>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Total Revenue", currency_brl(metrics["total_revenue"]), metrics["revenue_delta"], icon="$", accent="cyan")
    with k2:
        render_kpi_card("Orders", compact_number(metrics["orders"]), metrics["orders_delta"], icon="#", accent="violet")
    with k3:
        render_kpi_card("Customers", compact_number(metrics["customers"]), metrics["customers_delta"], icon="◎", accent="green")
    with k4:
        render_kpi_card("Avg Order Value", currency_brl(metrics["avg_order_value"]), metrics["aov_delta"], icon="◆", accent="amber")

    left, right = st.columns([1.55, 1])
    with left:
        render_chart_card("Revenue and order momentum", "Monthly growth intelligence", revenue_trend_chart(monthly), height=430)
    with right:
        st.markdown('<div class="panel-title">Executive AI Brief</div>', unsafe_allow_html=True)
        for insight in generate_business_insights(data)[:3]:
            render_insight_card(
                insight["title"],
                insight["body"],
                insight["recommendation"],
                insight.get("severity", "info"),
            )

    c1, c2 = st.columns([1.1, 0.9])
    with c1:
        render_chart_card("Top revenue categories", "Category concentration", category_bar_chart(category_revenue(data)), height=430)
    with c2:
        render_chart_card("Market performance", "State-level revenue and order density", state_revenue_chart(state_revenue(data)), height=430)

    st.markdown(
        f"""
        <section class="metric-strip">
            <div><span>Avg delivery</span><strong>{metrics['avg_delivery_days']:.1f} days</strong></div>
            <div><span>Review quality</span><strong>{metrics['review_score']:.2f} / 5</strong></div>
            <div><span>Active months</span><strong>{len(monthly)}</strong></div>
        </section>
        """,
        unsafe_allow_html=True,
    )
