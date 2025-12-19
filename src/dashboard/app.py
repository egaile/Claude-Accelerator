"""Claude Partner Accelerator - Streamlit Dashboard."""

import os
import sys

import streamlit as st

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

# Page configuration
st.set_page_config(
    page_title="Claude Partner Accelerator",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .stMetric {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar navigation
st.sidebar.title("🚀 CPA Dashboard")
page = st.sidebar.radio(
    "Navigation",
    ["Overview", "Templates", "Routing Demo", "Cost Analysis"],
    index=0,
)

# API URL configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")
st.sidebar.markdown("---")
st.sidebar.markdown(f"**API:** `{API_URL}`")


def main():
    """Main dashboard entry point."""
    if page == "Overview":
        from src.dashboard.pages.overview import render_overview
        render_overview(API_URL)
    elif page == "Templates":
        from src.dashboard.pages.templates import render_templates
        render_templates(API_URL)
    elif page == "Routing Demo":
        from src.dashboard.pages.routing_demo import render_routing_demo
        render_routing_demo(API_URL)
    elif page == "Cost Analysis":
        from src.dashboard.pages.costs import render_costs
        render_costs(API_URL)


if __name__ == "__main__":
    main()
