import streamlit as st
from streamlit_option_menu import option_menu

st.set_page_config(
    page_title="AI E-Commerce Intelligence Platform",
    layout="wide"
)

# LOAD CSS
with open("dashboard/styles/main.css") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

# SIDEBAR
with st.sidebar:

    selected = option_menu(
        menu_title="Analytics Platform",
        options=[
            "Overview",
            "Sales Intelligence",
            "Customer Intelligence",
            "Forecasting",
            "AI Insights"
        ],
        icons=[
            "speedometer2",
            "graph-up",
            "people",
            "bar-chart",
            "robot"
        ],
        default_index=0
    )

st.title("🚀 AI-Powered E-Commerce Intelligence Platform")

st.markdown("---")

# KPI CARDS
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(
        '''
        <div class="glass-card">
            <h3>Total Revenue</h3>
            <h1>R$ 16.4M</h1>
            <p>↑ 12.4%</p>
        </div>
        ''',
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        '''
        <div class="glass-card">
            <h3>Total Orders</h3>
            <h1>99K</h1>
            <p>↑ 8.1%</p>
        </div>
        ''',
        unsafe_allow_html=True
    )

with col3:
    st.markdown(
        '''
        <div class="glass-card">
            <h3>Customers</h3>
            <h1>96K</h1>
            <p>↑ 5.8%</p>
        </div>
        ''',
        unsafe_allow_html=True
    )

with col4:
    st.markdown(
        '''
        <div class="glass-card">
            <h3>Avg Delivery</h3>
            <h1>12 Days</h1>
            <p>↓ 2.3%</p>
        </div>
        ''',
        unsafe_allow_html=True
<<<<<<< ours
<<<<<<< ours
    )
=======
    )
>>>>>>> theirs
=======
    )
>>>>>>> theirs
