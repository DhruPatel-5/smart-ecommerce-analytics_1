from __future__ import annotations

from html import escape

import streamlit as st


def render_stat_card(label: str, value: str, helper: str | None = None, tone: str = "primary") -> None:
    st.markdown(
        f"""
        <article class="stat-card stat-card-{escape(tone)}">
            <span>{escape(label)}</span>
            <strong>{escape(value)}</strong>
            <p>{escape(helper or "")}</p>
        </article>
        """,
        unsafe_allow_html=True,
    )
