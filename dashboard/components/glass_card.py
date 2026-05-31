from __future__ import annotations

from contextlib import contextmanager
from html import escape
from typing import Iterator

import streamlit as st


@contextmanager
def glass_panel(title: str | None = None, subtitle: str | None = None, class_name: str = "") -> Iterator[None]:
    heading = ""
    if title:
        heading = f"""
        <div class="glass-card-heading">
            <p>{escape(subtitle or "")}</p>
            <h3>{escape(title)}</h3>
        </div>
        """
    st.markdown(f'<section class="glass-shell {escape(class_name)}">{heading}', unsafe_allow_html=True)
    try:
        yield
    finally:
        st.markdown("</section>", unsafe_allow_html=True)
