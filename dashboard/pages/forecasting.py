from __future__ import annotations

import streamlit as st

from dashboard.components.chart_card import render_chart_card
from dashboard.components.charts import forecast_chart
from dashboard.components.kpi_card import render_kpi_card
from dashboard.services.forecasting_service import build_forecast, forecast_summary
from dashboard.services.metrics_service import get_filtered_dataset, monthly_business_metrics
from dashboard.utils.formatters import compact_number, currency_brl


def render_forecasting() -> None:
    data = get_filtered_dataset()
    horizon = st.segmented_control("Forecast horizon", [30, 60, 90], default=90)
    target_label = st.segmented_control("Signal", ["Revenue", "Orders"], default="Revenue")
    target = "revenue" if target_label == "Revenue" else "orders"

    monthly = monthly_business_metrics(data)
    forecast = build_forecast(data, target=target, periods=int(horizon))
    summary = forecast_summary(forecast, int(horizon))

    a, b, c = st.columns(3)
    with a:
        value = currency_brl(summary["forecast_total"]) if target == "revenue" else compact_number(summary["forecast_total"])
        render_kpi_card(f"{horizon}-day forecast", value, icon="↗", accent="cyan")
    with b:
        value = currency_brl(summary["daily_average"]) if target == "revenue" else compact_number(summary["daily_average"])
        render_kpi_card("Daily run rate", value, icon="≈", accent="violet")
    with c:
        render_kpi_card("Confidence width", currency_brl(summary["confidence_width"]), icon="±", accent="amber")

    render_chart_card(
        f"{target_label} forecast with confidence interval",
        "Prophet-powered predictive planning",
        forecast_chart(monthly, forecast, target),
        height=540,
    )
