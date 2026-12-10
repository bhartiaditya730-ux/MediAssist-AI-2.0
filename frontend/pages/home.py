"""
Home Page Module (mirrors main dashboard for direct /home navigation).
"""

import streamlit as st
from frontend.app import render_home_dashboard

st.set_page_config(
    page_title="Home | MediAssist AI",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

render_home_dashboard()
