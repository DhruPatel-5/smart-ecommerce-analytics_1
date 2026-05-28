from __future__ import annotations

import streamlit as st

from dashboard.components.insight_card import render_insight_card
from dashboard.services.insights_service import generate_business_insights
from dashboard.services.metrics_service import get_filtered_dataset


def render_ai_insights() -> None:
    data = get_filtered_dataset()
    st.markdown(
        """
        <section class="hero-panel compact">
            <div>
                <p class="eyebrow">Insight engine</p>
                <h2>Automatic executive narratives generated from revenue, operations, customer, and anomaly signals.</h2>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    cols = st.columns(2)
    for index, insight in enumerate(generate_business_insights(data)):
        with cols[index % 2]:
            render_insight_card(insight["title"], insight["body"], insight["recommendation"], insight.get("severity", "info"))
