"""Routing demo page for the dashboard."""

import httpx
import streamlit as st


def render_routing_demo(api_url: str):
    """Render the routing demo page."""
    st.title("🎯 Routing Demo")
    st.markdown("Test the intelligent model routing system.")

    # Two columns: input and results
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Input")

        prompt = st.text_area(
            "Prompt",
            value="Classify this email as spam or not spam: 'Congratulations! You've won a million dollars!'",
            height=150,
            help="Enter the prompt to analyze",
        )

        system_prompt = st.text_area(
            "System Prompt (optional)",
            value="",
            height=100,
            help="Optional system prompt for context",
        )

        max_tokens = st.slider(
            "Max Tokens",
            min_value=50,
            max_value=4000,
            value=500,
            help="Expected maximum tokens for the response",
        )

        st.markdown("**Constraints (optional):**")
        col_a, col_b = st.columns(2)
        with col_a:
            max_latency = st.number_input(
                "Max Latency (ms)",
                min_value=0,
                max_value=10000,
                value=0,
                help="0 = no constraint",
            )
        with col_b:
            max_cost = st.number_input(
                "Max Cost ($)",
                min_value=0.0,
                max_value=1.0,
                value=0.0,
                step=0.001,
                format="%.4f",
                help="0 = no constraint",
            )

        require_quality = st.checkbox("Require Highest Quality")

        # Route button
        if st.button("🔍 Get Routing Recommendation", type="primary"):
            with st.spinner("Analyzing prompt..."):
                try:
                    request_body = {
                        "prompt": prompt,
                        "max_tokens": max_tokens,
                    }

                    if system_prompt:
                        request_body["system_prompt"] = system_prompt

                    constraints = {}
                    if max_latency > 0:
                        constraints["max_latency_ms"] = max_latency
                    if max_cost > 0:
                        constraints["max_cost_per_request"] = max_cost
                    if require_quality:
                        constraints["require_highest_quality"] = True

                    if constraints:
                        request_body["constraints"] = constraints

                    response = httpx.post(
                        f"{api_url}/v1/route",
                        json=request_body,
                        timeout=30.0,
                    )

                    if response.status_code == 200:
                        st.session_state["routing_result"] = response.json()
                    else:
                        st.error(f"Routing failed: {response.text}")
                        st.session_state["routing_result"] = None

                except Exception as e:
                    st.error(f"Error: {e}")
                    st.session_state["routing_result"] = None

    with col2:
        st.subheader("Routing Decision")

        result = st.session_state.get("routing_result")

        if result:
            # Main recommendation
            model = result["recommended_model"]
            model_name = model.split("-")[1].title() if "-" in model else model

            # Complexity visualization
            complexity = result["complexity_score"]
            if complexity < 0.3:
                complexity_color = "🟢"
                complexity_label = "Low"
            elif complexity < 0.7:
                complexity_color = "🟡"
                complexity_label = "Medium"
            else:
                complexity_color = "🔴"
                complexity_label = "High"

            st.markdown(f"### Recommended: **{model_name}**")

            # Metrics
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric(
                    "Complexity Score",
                    f"{complexity:.2f}",
                    delta=f"{complexity_color} {complexity_label}",
                )
            with col_b:
                st.metric("Task Type", result["detected_task_type"].replace("_", " ").title())

            # Cost and latency
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("Est. Cost", f"${result['estimated_cost']['total_cost']:.4f}")
            with col_b:
                st.metric("Est. Latency", f"{result['estimated_latency_ms']}ms")

            # Reasoning
            st.markdown("**Reasoning:**")
            st.info(result["reasoning"])

            # Alternatives
            if result.get("alternatives"):
                st.markdown("**Alternatives:**")
                for alt in result["alternatives"]:
                    alt_name = alt["model"].split("-")[1].title() if "-" in alt["model"] else alt["model"]
                    st.markdown(f"- **{alt_name}**: {alt['trade_off']}")
                    st.caption(f"  Cost: ${alt['estimated_cost']['total_cost']:.4f} | Latency: {alt['estimated_latency_ms']}ms")

            # Execute with recommendation
            st.markdown("---")
            if st.button("⚡ Execute with Recommended Model"):
                with st.spinner("Executing..."):
                    try:
                        exec_body = {
                            "prompt": prompt,
                            "max_tokens": max_tokens,
                        }
                        if system_prompt:
                            exec_body["system_prompt"] = system_prompt

                        exec_response = httpx.post(
                            f"{api_url}/v1/complete",
                            json=exec_body,
                            timeout=60.0,
                        )

                        if exec_response.status_code == 200:
                            exec_result = exec_response.json()
                            st.success("Completed!")
                            st.markdown("**Response:**")
                            st.markdown(exec_result["content"])

                            st.caption(
                                f"Model: {exec_result['model_used']} | "
                                f"Latency: {exec_result['latency_ms']}ms | "
                                f"Cost: ${exec_result['cost']['total_cost']:.4f}"
                            )
                        else:
                            st.error(f"Execution failed: {exec_response.text}")

                    except Exception as e:
                        st.error(f"Error: {e}")

        else:
            st.info("Enter a prompt and click 'Get Routing Recommendation' to see results.")

    # Example prompts
    st.markdown("---")
    st.subheader("Example Prompts")

    examples = [
        {
            "name": "Simple Classification",
            "prompt": "Is this email spam? 'You won a prize!'",
            "expected": "Haiku (low complexity)",
        },
        {
            "name": "Code Review",
            "prompt": "Review this Python function for bugs and improvements:\n\ndef factorial(n):\n    if n == 0: return 1\n    return n * factorial(n-1)",
            "expected": "Sonnet (code task)",
        },
        {
            "name": "Complex Reasoning",
            "prompt": "Analyze the trade-offs between microservices and monolithic architectures for a financial services startup. Consider scalability, compliance, development velocity, and operational complexity. Provide step-by-step reasoning.",
            "expected": "Opus (high complexity reasoning)",
        },
        {
            "name": "Structured Extraction",
            "prompt": "Extract the following from this text: name, company, email, phone.\n\nText: John Smith, CEO of Acme Corp, can be reached at john@acme.com or 555-1234.",
            "expected": "Haiku (extraction task)",
        },
    ]

    cols = st.columns(2)
    for i, example in enumerate(examples):
        with cols[i % 2]:
            with st.expander(f"📌 {example['name']}"):
                st.code(example["prompt"], language=None)
                st.caption(f"Expected: {example['expected']}")
                if st.button(f"Use this prompt", key=f"example_{i}"):
                    st.session_state["demo_prompt"] = example["prompt"]
                    st.rerun()
