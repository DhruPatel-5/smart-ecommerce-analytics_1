from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = ROOT_DIR.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from dashboard.components.layout import render_sidebar, render_topbar
from dashboard.pages.ai_insights import render_ai_insights
from dashboard.pages.customer_intelligence import render_customer_intelligence
from dashboard.pages.executive_overview import render_executive_overview
from dashboard.pages.forecasting import render_forecasting
from dashboard.pages.operations_analytics import render_operations_analytics
from dashboard.pages.sales_intelligence import render_sales_intelligence
from dashboard.utils.ui import inject_global_css


st.set_page_config(
    page_title="AI E-Commerce Intelligence Platform",
    page_icon="dashboard/assets/app-icon.svg",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css(ROOT_DIR / "styles" / "main.css")

PAGES = {
    "Executive Overview": render_executive_overview,
    "Sales Intelligence": render_sales_intelligence,
    "Customer Intelligence": render_customer_intelligence,
    "Forecasting": render_forecasting,
    "AI Insights": render_ai_insights,
    "Operations Analytics": render_operations_analytics,
}


def main() -> None:
    selected_page = render_sidebar(list(PAGES.keys()))
    render_topbar(selected_page)
    PAGES[selected_page]()


if __name__ == "__main__":
    main()
