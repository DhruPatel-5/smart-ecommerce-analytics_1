from __future__ import annotations

import streamlit as st
from plotly.graph_objects import Figure


def render_chart_card(title: str, subtitle: str, figure: Figure, height: int = 420) -> None:
    """Render a Plotly chart inside a consistent glass panel."""
    with st.container(border=False):
        st.markdown(
            f"""
            <div class="section-heading">
                <div>
                    <p>{subtitle}</p>
                    <h3>{title}</h3>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        figure.update_layout(height=height)
        st.plotly_chart(figure, use_container_width=True, config={"displayModeBar": False})
