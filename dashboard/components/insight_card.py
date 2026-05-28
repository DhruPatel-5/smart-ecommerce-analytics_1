from __future__ import annotations

from html import escape

import streamlit as st


def render_insight_card(title: str, body: str, recommendation: str, severity: str = "info") -> None:
    st.markdown(
        f"""
        <article class="insight-card insight-{escape(severity)}">
            <div class="insight-card__eyebrow">{escape(severity.upper())}</div>
            <h4>{escape(title)}</h4>
            <p>{escape(body)}</p>
            <div class="insight-card__recommendation">{escape(recommendation)}</div>
        </article>
        """,
        unsafe_allow_html=True,
    )
