"""Overview page for the dashboard."""

import httpx
import streamlit as st


def render_overview(api_url: str):
    """Render the overview page."""
    st.markdown('<h1 class="main-header">Claude Partner Accelerator</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-header">Intelligent Model Routing & Prompt Templates for Claude</p>',
        unsafe_allow_html=True,
    )

    # Health check
    try:
        response = httpx.get(f"{api_url}/v1/health", timeout=5.0)
        health_data = response.json()
        status = health_data.get("status", "unknown")
        status_color = "🟢" if status == "healthy" else "🔴"
    except Exception:
        status = "unavailable"
        status_color = "🔴"
        health_data = {}

    # Status row
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("API Status", f"{status_color} {status.title()}")
    with col2:
        st.metric("Version", health_data.get("version", "0.1.0"))
    with col3:
        st.metric("Environment", health_data.get("environment", "development"))

    st.markdown("---")

    # Feature cards
    st.subheader("Features")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🎯 Intelligent Model Routing")
        st.markdown("""
        Automatically selects the optimal Claude model based on:
        - Task complexity analysis
        - Latency requirements
        - Cost constraints
        - Quality requirements

        **Models:**
        - **Haiku** (< 0.3 complexity) - Fast & cheap
        - **Sonnet** (0.3-0.7) - Balanced
        - **Opus** (> 0.7) - Highest quality
        """)

        st.markdown("### 💰 Cost Visibility")
        st.markdown("""
        Track and optimize your Claude usage:
        - Real-time cost tracking
        - Usage breakdown by model
        - Optimization recommendations
        - Monthly projections
        """)

    with col2:
        st.markdown("### 📝 Prompt Templates")
        st.markdown("""
        Pre-built templates for common use cases:
        - **RAG Q&A** - Document retrieval with citations
        - **Extraction** - Structured data extraction
        - **Classification** - Multi-label categorization
        - **Code Review** - Analysis with severity levels
        - **Summarization** - Adaptive length output
        - **Conversation** - Stateful chat
        """)

        st.markdown("### 🔬 Evaluation Harness")
        st.markdown("""
        Compare and optimize prompts:
        - Model comparison (A/B testing)
        - Prompt variation testing
        - LLM-as-judge scoring
        - Quality metrics tracking
        """)

    st.markdown("---")

    # Quick stats (if available)
    st.subheader("Quick Stats")

    try:
        usage_response = httpx.get(f"{api_url}/v1/usage/summary?days=7", timeout=5.0)
        if usage_response.status_code == 200:
            usage_data = usage_response.json()

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Requests (7d)", usage_data.get("total_requests", 0))
            with col2:
                st.metric("Total Cost (7d)", f"${usage_data.get('total_cost', 0):.2f}")
            with col3:
                daily = usage_data.get("daily_breakdown", [])
                avg_latency = sum(d.get("avg_latency_ms", 0) for d in daily) / len(daily) if daily else 0
                st.metric("Avg Latency", f"{avg_latency:.0f}ms")
            with col4:
                total_tokens = sum(
                    d.get("total_input_tokens", 0) + d.get("total_output_tokens", 0)
                    for d in daily
                )
                st.metric("Tokens (7d)", f"{total_tokens:,}")
        else:
            st.info("No usage data available yet. Start making API calls to see stats.")
    except Exception as e:
        st.info("Usage tracking will appear here once you start using the API.")

    # API endpoints reference
    st.markdown("---")
    st.subheader("API Endpoints")

    endpoints = [
        ("POST", "/v1/route", "Get model routing recommendation"),
        ("POST", "/v1/complete", "Execute completion with auto-routing"),
        ("GET", "/v1/templates", "List available templates"),
        ("GET", "/v1/templates/{id}", "Get template details"),
        ("POST", "/v1/templates/{id}/execute", "Execute a template"),
        ("GET", "/v1/usage/summary", "Get usage summary"),
        ("GET", "/v1/usage/costs", "Get cost breakdown"),
        ("GET", "/v1/health", "Health check"),
    ]

    for method, path, description in endpoints:
        col1, col2, col3 = st.columns([1, 2, 4])
        with col1:
            if method == "GET":
                st.markdown(f"🟢 `{method}`")
            else:
                st.markdown(f"🔵 `{method}`")
        with col2:
            st.code(path, language=None)
        with col3:
            st.write(description)
