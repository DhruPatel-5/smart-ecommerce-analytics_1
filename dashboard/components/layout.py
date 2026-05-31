from __future__ import annotations

from datetime import datetime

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
                "container": {"padding": "0", "background": "transparent", "background-color": "transparent", "box-shadow": "none"},
                "icon": {"color": "#A8BFFF", "font-size": "17px"},
                "nav-link": {
                    "color": "#D8E2F2",
                    "background": "transparent",
                    "background-color": "transparent",
                    "font-size": "14px",
                    "font-weight": "600",
                    "border-radius": "16px",
                    "margin": "5px 0",
                    "padding": "13px 15px",
                },
                "nav-link-selected": {
                    "background": "linear-gradient(135deg, rgba(79,140,255,.28), rgba(109,93,246,.22), rgba(128,177,85,.16))",
                    "box-shadow": "0 0 30px rgba(79,140,255,.30), inset 0 1px 0 rgba(255,255,255,.24)",
                    "color": "#FFFFFF",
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
    last_refresh = datetime.now().strftime("%d %b %Y, %I:%M %p")
    st.markdown(
        f"""
        <section class="platform-hero">
            <div class="platform-hero__content">
                <div class="platform-hero__logo">CIQ</div>
                <div>
                    <p class="eyebrow">CommerceIQ</p>
                    <h1>AI-Powered E-Commerce Intelligence Platform</h1>
                    <p class="platform-hero__subtitle">
                        Real-time Analytics • Forecasting • Customer Intelligence • Operations Monitoring
                    </p>
                </div>
            </div>
            <aside class="platform-hero__badge">
                <div>
                    <span class="status-dot"></span>
                    <strong>PostgreSQL Connected</strong>
                </div>
                <p>Dataset: Olist Brazil</p>
                <p>Last Refresh: {last_refresh}</p>
            </aside>
        </section>
        <div class="platform-hero__divider"></div>
        """,
        unsafe_allow_html=True,
    )
