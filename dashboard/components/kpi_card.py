from __future__ import annotations

from html import escape

import streamlit as st


def render_kpi_card(
    title: str,
    value: str,
    delta: float | None = None,
    caption: str | None = None,
    icon: str = "*",
    accent: str = "cyan",
) -> None:
    """Render a reusable executive KPI card with trend direction."""
    direction = "neutral"
    arrow = "->"
    delta_text = "stable"
    if delta is not None:
        direction = "positive" if delta >= 0 else "negative"
        arrow = "up" if delta >= 0 else "down"
        delta_text = f"{abs(delta):.1f}%"

    st.markdown(
        f"""
        <section class="kpi-card kpi-{escape(accent)}">
            <div class="kpi-card__top">
                <span class="kpi-card__icon">{escape(icon)}</span>
                <span class="kpi-card__trend trend-{direction}">{arrow} {delta_text}</span>
            </div>
            <div class="kpi-card__label">{escape(title)}</div>
            <div class="kpi-card__value">{escape(value)}</div>
            <div class="kpi-card__caption">{escape(caption or "Compared with previous month")}</div>
        </section>
        """,
        unsafe_allow_html=True,
    )
