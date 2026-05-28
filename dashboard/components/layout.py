from __future__ import annotations

import streamlit as st
from streamlit_option_menu import option_menu


PAGE_ICONS = {
    "Executive Overview": "speedometer2",
    "Sales Intelligence": "graph-up-arrow",
    "Customer Intelligence": "people",
    "Forecasting": "activity",
    "AI Insights": "stars",
    "Operations Analytics": "truck",
}


def render_sidebar(pages: list[str]) -> str:
    with st.sidebar:
        st.markdown(
            """
            <div class="brand-block">
                <div class="brand-mark">AI</div>
                <div>
                    <h1>CommerceIQ</h1>
                    <p>Enterprise Intelligence</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        selected = option_menu(
            menu_title=None,
            options=pages,
            icons=[PAGE_ICONS.get(page, "circle") for page in pages],
            default_index=0,
            styles={
                "container": {"padding": "0", "background-color": "transparent"},
                "icon": {"color": "#8ea4c8", "font-size": "17px"},
                "nav-link": {
                    "color": "#aab7d4",
                    "font-size": "14px",
                    "font-weight": "600",
                    "border-radius": "12px",
                    "margin": "4px 0",
                    "padding": "12px 14px",
                },
                "nav-link-selected": {
                    "background": "linear-gradient(135deg, rgba(56,189,248,.28), rgba(167,139,250,.24))",
                    "color": "#ffffff",
                },
            },
        )
        st.markdown(
            """
            <div class="sidebar-status">
                <span></span>
                PostgreSQL live intelligence
            </div>
            """,
            unsafe_allow_html=True,
        )
    return selected


def render_topbar(page_title: str) -> None:
    st.markdown(
        f"""
        <header class="topbar">
            <div>
                <p class="eyebrow">AI-powered e-commerce command center</p>
                <h1>{page_title}</h1>
            </div>
            <div class="topbar__pill">Olist Brazil Dataset</div>
        </header>
        """,
        unsafe_allow_html=True,
    )
