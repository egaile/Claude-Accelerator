"""Cost analysis page for the dashboard."""

import httpx
import streamlit as st

try:
    import pandas as pd
    import plotly.express as px
    import plotly.graph_objects as go
    HAS_PLOTTING = True
except ImportError:
    HAS_PLOTTING = False


def render_costs(api_url: str):
    """Render the cost analysis page."""
    st.title("💰 Cost Analysis")
    st.markdown("Track and optimize your Claude API spending.")

    # Time period selector
    days = st.selectbox(
        "Time Period",
        options=[7, 14, 30, 60, 90],
        format_func=lambda x: f"Last {x} days",
        index=0,
    )

    # Fetch data
    try:
        # Usage summary
        summary_response = httpx.get(
            f"{api_url}/v1/usage/summary?days={days}",
            timeout=10.0,
        )

        # Cost breakdown by model
        model_breakdown_response = httpx.get(
            f"{api_url}/v1/usage/costs?days={days}&breakdown_by=model",
            timeout=10.0,
        )

        # Cost breakdown by task type
        task_breakdown_response = httpx.get(
            f"{api_url}/v1/usage/costs?days={days}&breakdown_by=task_type",
            timeout=10.0,
        )

        # Total cost
        total_cost_response = httpx.get(
            f"{api_url}/v1/usage/total-cost?days={days}",
            timeout=10.0,
        )

        if summary_response.status_code != 200:
            st.info("No usage data available yet. Start making API calls to see analytics.")
            _render_cost_calculator()
            return

        summary = summary_response.json()
        model_breakdown = model_breakdown_response.json() if model_breakdown_response.status_code == 200 else {}
        task_breakdown = task_breakdown_response.json() if task_breakdown_response.status_code == 200 else {}
        total_cost = total_cost_response.json() if total_cost_response.status_code == 200 else {}

    except Exception as e:
        st.error(f"Could not connect to API: {e}")
        _render_cost_calculator()
        return

    # Top metrics row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Cost",
            f"${total_cost.get('total_cost', 0):.2f}",
            help=f"Total spend over {days} days",
        )

    with col2:
        st.metric(
            "Daily Average",
            f"${total_cost.get('daily_average', 0):.2f}",
        )

    with col3:
        st.metric(
            "Monthly Projection",
            f"${total_cost.get('monthly_projection', 0):.2f}",
        )

    with col4:
        st.metric(
            "Total Requests",
            f"{summary.get('total_requests', 0):,}",
        )

    st.markdown("---")

    # Charts row
    if HAS_PLOTTING:
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Cost by Model")
            if model_breakdown.get("items"):
                df = pd.DataFrame(model_breakdown["items"])
                df["model_name"] = df["category"].apply(
                    lambda x: x.split("-")[1].title() if "-" in x else x
                )
                fig = px.pie(
                    df,
                    values="total_cost",
                    names="model_name",
                    color="model_name",
                    color_discrete_map={
                        "Haiku": "#00C853",
                        "Sonnet": "#2196F3",
                        "Opus": "#9C27B0",
                    },
                )
                fig.update_traces(textposition="inside", textinfo="percent+label")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data available")

        with col2:
            st.subheader("Cost by Task Type")
            if task_breakdown.get("items"):
                df = pd.DataFrame(task_breakdown["items"])
                df["task_name"] = df["category"].apply(
                    lambda x: x.replace("_", " ").title() if x else "Unknown"
                )
                fig = px.bar(
                    df,
                    x="task_name",
                    y="total_cost",
                    color="total_cost",
                    color_continuous_scale="Blues",
                )
                fig.update_layout(showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data available")

        # Daily trend
        st.subheader("Daily Cost Trend")
        if summary.get("daily_breakdown"):
            df = pd.DataFrame(summary["daily_breakdown"])
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df["date"],
                y=df["total_cost"],
                mode="lines+markers",
                name="Cost",
                line=dict(color="#2196F3", width=2),
                fill="tozeroy",
                fillcolor="rgba(33, 150, 243, 0.1)",
            ))
            fig.update_layout(
                xaxis_title="Date",
                yaxis_title="Cost ($)",
                hovermode="x unified",
            )
            st.plotly_chart(fig, use_container_width=True)

            # Daily breakdown table
            with st.expander("View Daily Breakdown"):
                df["total_tokens"] = df["total_input_tokens"] + df["total_output_tokens"]
                st.dataframe(
                    df[["date", "request_count", "total_tokens", "total_cost", "avg_latency_ms"]],
                    use_container_width=True,
                )
        else:
            st.info("No daily data available")
    else:
        st.warning("Install plotly and pandas for charts: `pip install plotly pandas`")

        # Show data as tables
        st.subheader("Cost by Model")
        if model_breakdown.get("items"):
            for item in model_breakdown["items"]:
                st.write(f"- {item['category']}: ${item['total_cost']:.4f} ({item['request_count']} requests)")

        st.subheader("Cost by Task Type")
        if task_breakdown.get("items"):
            for item in task_breakdown["items"]:
                st.write(f"- {item['category'] or 'Unknown'}: ${item['total_cost']:.4f}")

    st.markdown("---")

    # Cost calculator
    _render_cost_calculator()


def _render_cost_calculator():
    """Render the cost calculator section."""
    st.subheader("💵 Cost Calculator")
    st.markdown("Estimate costs for your usage.")

    col1, col2, col3 = st.columns(3)

    with col1:
        daily_requests = st.number_input(
            "Daily Requests",
            min_value=1,
            max_value=100000,
            value=100,
        )

    with col2:
        avg_input_tokens = st.number_input(
            "Avg Input Tokens",
            min_value=10,
            max_value=100000,
            value=500,
        )

    with col3:
        avg_output_tokens = st.number_input(
            "Avg Output Tokens",
            min_value=10,
            max_value=10000,
            value=200,
        )

    st.markdown("**Model Distribution:**")
    col1, col2, col3 = st.columns(3)

    with col1:
        haiku_pct = st.slider("Haiku %", 0, 100, 40)
    with col2:
        sonnet_pct = st.slider("Sonnet %", 0, 100, 50)
    with col3:
        opus_pct = st.slider("Opus %", 0, 100, 10)

    # Normalize
    total_pct = haiku_pct + sonnet_pct + opus_pct
    if total_pct > 0:
        haiku_pct_norm = haiku_pct / total_pct
        sonnet_pct_norm = sonnet_pct / total_pct
        opus_pct_norm = opus_pct / total_pct
    else:
        haiku_pct_norm = sonnet_pct_norm = opus_pct_norm = 0.33

    # Pricing
    PRICING = {
        "haiku": {"input": 0.00025, "output": 0.00125},
        "sonnet": {"input": 0.003, "output": 0.015},
        "opus": {"input": 0.015, "output": 0.075},
    }

    # Calculate costs
    def calc_cost(model, input_tokens, output_tokens):
        p = PRICING[model]
        return (input_tokens / 1000 * p["input"]) + (output_tokens / 1000 * p["output"])

    haiku_cost = calc_cost("haiku", avg_input_tokens, avg_output_tokens) * daily_requests * haiku_pct_norm
    sonnet_cost = calc_cost("sonnet", avg_input_tokens, avg_output_tokens) * daily_requests * sonnet_pct_norm
    opus_cost = calc_cost("opus", avg_input_tokens, avg_output_tokens) * daily_requests * opus_pct_norm

    daily_total = haiku_cost + sonnet_cost + opus_cost
    monthly_total = daily_total * 30

    st.markdown("---")
    st.markdown("**Estimated Costs:**")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Daily", f"${daily_total:.2f}")
    with col2:
        st.metric("Weekly", f"${daily_total * 7:.2f}")
    with col3:
        st.metric("Monthly", f"${monthly_total:.2f}")
    with col4:
        st.metric("Yearly", f"${monthly_total * 12:.2f}")

    # Savings from routing
    no_routing_cost = calc_cost("sonnet", avg_input_tokens, avg_output_tokens) * daily_requests * 30
    savings = no_routing_cost - monthly_total
    savings_pct = (savings / no_routing_cost * 100) if no_routing_cost > 0 else 0

    if savings > 0:
        st.success(f"💡 **Routing Savings:** ${savings:.2f}/month ({savings_pct:.1f}%) vs. always using Sonnet")
