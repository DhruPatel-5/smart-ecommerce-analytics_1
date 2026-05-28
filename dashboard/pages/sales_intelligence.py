from __future__ import annotations

import streamlit as st

from dashboard.components.chart_card import render_chart_card
from dashboard.components.charts import (
    category_performance_chart,
    daily_orders_chart,
    order_status_stacked_chart,
    payment_method_donut,
    revenue_anomaly_indicator_chart,
    revenue_heatmap_chart,
    sales_revenue_area_chart,
)
from dashboard.components.kpi_card import render_kpi_card
from dashboard.components.section_header import render_section_header, render_trend_indicator
from dashboard.services.sales_service import (
    calculate_sales_kpis,
    category_performance,
    daily_order_trend,
    get_filtered_sales_data,
    get_sales_filter_options,
    monthly_revenue,
    order_status_mix,
    payment_method_mix,
    revenue_anomalies,
    revenue_heatmap,
)
from dashboard.utils.formatters import compact_number, currency_brl


def render_sales_intelligence() -> None:
    options = get_sales_filter_options()

    st.markdown(
        """
        <section class="hero-panel compact sales-hero">
            <div>
                <p class="eyebrow">Revenue command center</p>
                <h2>Track demand, category performance, payment behavior, and revenue risk from live Olist sales facts.</h2>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=False):
        f1, f2, f3, f4 = st.columns([1, 1, 1.45, 1.35])
        start_date = f1.date_input(
            "Start date",
            options["min_date"],
            min_value=options["min_date"],
            max_value=options["max_date"],
            key="sales_start_date",
        )
        end_date = f2.date_input(
            "End date",
            options["max_date"],
            min_value=options["min_date"],
            max_value=options["max_date"],
            key="sales_end_date",
        )
        selected_categories = f3.multiselect(
            "Product categories",
            options["categories"],
            default=[],
            max_selections=8,
            placeholder="All categories",
            key="sales_categories",
        )
        selected_states = f4.multiselect(
            "Markets",
            options["states"],
            default=[],
            placeholder="All states",
            key="sales_states",
        )

    facts, payments = get_filtered_sales_data(start_date, end_date, tuple(selected_categories), tuple(selected_states))
    if facts.empty:
        st.warning("No sales records match the selected filters.")
        return

    kpis = calculate_sales_kpis(facts)
    monthly = monthly_revenue(facts)
    daily = daily_order_trend(facts)
    category = category_performance(facts)
    heatmap = revenue_heatmap(facts)
    status = order_status_mix(facts)
    payment_mix = payment_method_mix(payments)
    anomalies = revenue_anomalies(facts)
    anomaly_count = int(anomalies["is_anomaly"].sum()) if "is_anomaly" in anomalies else 0

    render_section_header(
        "Sales Performance",
        "Monthly comparisons, revenue quality, and current commercial momentum",
        badge=f"{len(facts):,} sales rows",
    )
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card(
            "Net Revenue",
            currency_brl(kpis["revenue"]),
            kpis["revenue_growth"],
            "Item revenue vs previous month",
            icon="$",
            accent="cyan",
        )
    with k2:
        render_kpi_card(
            "Orders",
            compact_number(kpis["orders"]),
            kpis["order_growth"],
            "Unique orders vs previous month",
            icon="#",
            accent="violet",
        )
    with k3:
        render_kpi_card(
            "Avg Order Value",
            currency_brl(kpis["aov"]),
            kpis["aov_growth"],
            "Revenue per order",
            icon="AOV",
            accent="green",
        )
    with k4:
        render_kpi_card(
            "Revenue Alerts",
            compact_number(anomaly_count),
            None,
            "Detected daily anomaly points",
            icon="!",
            accent="red" if anomaly_count else "amber",
        )

    t1, t2, t3, t4 = st.columns(4)
    with t1:
        render_trend_indicator("Items sold", compact_number(kpis["items"]), kpis["item_growth"])
    with t2:
        render_trend_indicator("Top category", _top_category_label(category), None)
    with t3:
        render_trend_indicator("Peak sales day", _peak_day_label(daily), None)
    with t4:
        render_trend_indicator("Payment leader", _payment_leader_label(payment_mix), None)

    top_left, top_right = st.columns([1.45, 1])
    with top_left:
        render_chart_card(
            "Monthly revenue tracking",
            "Revenue trend with 3-month moving average",
            sales_revenue_area_chart(monthly),
            height=470,
        )
    with top_right:
        render_chart_card(
            "Revenue by product category",
            "Top performing categories by item revenue",
            category_performance_chart(category),
            height=470,
        )

    mid_left, mid_right = st.columns([1.1, 0.9])
    with mid_left:
        render_chart_card(
            "Daily order trend",
            "Order demand with 7-day rolling average",
            daily_orders_chart(daily),
            height=430,
        )
    with mid_right:
        render_chart_card(
            "Payment method analytics",
            "Revenue contribution by payment type",
            payment_method_donut(payment_mix),
            height=430,
        )

    render_section_header("Revenue Risk and Operations", "Heatmap, order status, and revenue anomaly monitoring")
    bottom_left, bottom_right = st.columns([1.25, 1])
    with bottom_left:
        render_chart_card(
            "Revenue heatmap",
            "Revenue intensity by weekday and purchase hour",
            revenue_heatmap_chart(heatmap),
            height=460,
        )
    with bottom_right:
        render_chart_card(
            "Order status analytics",
            "Order volume and revenue by fulfillment state",
            order_status_stacked_chart(status),
            height=460,
        )

    render_chart_card(
        "Revenue anomaly indicators",
        "Daily revenue surveillance highlighting abnormal spikes and drops",
        revenue_anomaly_indicator_chart(anomalies),
        height=420,
    )

    _render_category_table(category)


def _top_category_label(category) -> str:
    if category.empty:
        return "n/a"
    name = str(category.iloc[0]["product_category_name"]).replace("_", " ")
    return name[:28]


def _peak_day_label(daily) -> str:
    if daily.empty:
        return "n/a"
    row = daily.sort_values("orders", ascending=False).iloc[0]
    return f"{row['date']:%d %b} ({int(row['orders'])})"


def _payment_leader_label(payment_mix) -> str:
    if payment_mix.empty:
        return "n/a"
    row = payment_mix.iloc[0]
    return f"{row['payment_type']} ({row['revenue'] / payment_mix['revenue'].sum() * 100:.0f}%)"


def _render_category_table(category) -> None:
    st.markdown('<div class="panel-title">Category leaderboard</div>', unsafe_allow_html=True)
    table = category.copy()
    table["category"] = table["product_category_name"].str.replace("_", " ", regex=False)
    table["revenue"] = table["revenue"].map(lambda value: f"R$ {value:,.0f}")
    table["share"] = table["share"].map(lambda value: f"{value:.1f}%")
    st.dataframe(
        table[["category", "revenue", "orders", "items", "share"]],
        use_container_width=True,
        hide_index=True,
        column_config={
            "category": "Category",
            "revenue": "Revenue",
            "orders": "Orders",
            "items": "Items",
            "share": "Share",
        },
    )
