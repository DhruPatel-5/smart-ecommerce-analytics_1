from __future__ import annotations

from html import escape

import streamlit as st


def render_section_header(title: str, subtitle: str, badge: str | None = None) -> None:
    badge_html = f'<span class="section-badge">{escape(badge)}</span>' if badge else ""
    st.markdown(
        f"""
        <div class="module-section-header">
            <div>
                <p>{escape(subtitle)}</p>
                <h2>{escape(title)}</h2>
            </div>
            {badge_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_trend_indicator(label: str, value: str, delta: float | None = None) -> None:
    direction = "neutral"
    delta_text = "stable"
    if delta is not None:
        direction = "positive" if delta >= 0 else "negative"
        delta_text = f"{delta:+.1f}%"
    st.markdown(
        f"""
        <div class="trend-indicator trend-indicator-{direction}">
            <span>{escape(label)}</span>
            <strong>{escape(value)}</strong>
            <em>{escape(delta_text)}</em>
        </div>
        """,
        unsafe_allow_html=True,
    )
