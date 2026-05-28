from __future__ import annotations

from pathlib import Path

import streamlit as st


def inject_global_css(css_path: Path) -> None:
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def render_page_stub(title: str, body: str) -> None:
    st.markdown(
        f"""
        <section class="glass-panel empty-state">
            <p class="eyebrow">Module ready</p>
            <h2>{title}</h2>
            <p>{body}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )
