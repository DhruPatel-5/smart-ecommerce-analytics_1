from __future__ import annotations

from pathlib import Path

import streamlit as st


def inject_global_css(css_path: Path) -> None:
    css_files = [
        css_path.parent / "design_tokens.css",
        css_path.parent / "layout.css",
        css_path.parent / "glassmorphism.css",
        css_path.parent / "animations.css",
        css_path,
    ]
    css = "\n".join(path.read_text(encoding="utf-8") for path in css_files if path.exists())
    if css:
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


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
