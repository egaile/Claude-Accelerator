"""Templates page for the dashboard."""

import json

import httpx
import streamlit as st


def render_templates(api_url: str):
    """Render the templates page."""
    st.title("📝 Prompt Templates")
    st.markdown("Explore and test pre-built prompt templates.")

    # Fetch templates
    try:
        response = httpx.get(f"{api_url}/v1/templates", timeout=10.0)
        if response.status_code == 200:
            templates_data = response.json()
            templates = templates_data.get("templates", [])
        else:
            st.error(f"Failed to fetch templates: {response.status_code}")
            templates = []
    except Exception as e:
        st.error(f"Could not connect to API: {e}")
        templates = []

    if not templates:
        st.info("No templates available. Make sure the API server is running.")
        return

    # Template selector
    template_options = {t["name"]: t["id"] for t in templates}
    selected_name = st.selectbox(
        "Select Template",
        options=list(template_options.keys()),
    )
    selected_id = template_options[selected_name]

    # Fetch template details
    try:
        detail_response = httpx.get(f"{api_url}/v1/templates/{selected_id}", timeout=10.0)
        if detail_response.status_code == 200:
            template = detail_response.json()
        else:
            st.error("Failed to fetch template details")
            return
    except Exception as e:
        st.error(f"Error fetching template: {e}")
        return

    # Display template info
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown(f"### {template['metadata']['name']}")
        st.markdown(template['metadata'].get('description', 'No description'))

    with col2:
        st.markdown("**Details:**")
        st.write(f"- Category: `{template['metadata']['category']}`")
        st.write(f"- Recommended Model: `{template['metadata']['recommended_model']}`")
        st.write(f"- Version: `{template['metadata']['version']}`")

    st.markdown("---")

    # Parameters input
    st.subheader("Parameters")

    parameters = template.get("parameters", [])
    param_values = {}

    if not parameters:
        st.info("This template has no parameters.")
    else:
        for param in parameters:
            param_name = param["name"]
            param_type = param["type"]
            param_required = param.get("required", True)
            param_default = param.get("default")
            param_description = param.get("description", "")
            param_options = param.get("options", [])

            label = f"{param_name} {'*' if param_required else ''}"

            if param_type == "enum" and param_options:
                default_idx = param_options.index(param_default) if param_default in param_options else 0
                param_values[param_name] = st.selectbox(
                    label,
                    options=param_options,
                    index=default_idx,
                    help=param_description,
                )
            elif param_type == "boolean":
                param_values[param_name] = st.checkbox(
                    label,
                    value=param_default if param_default is not None else False,
                    help=param_description,
                )
            elif param_type == "list":
                json_input = st.text_area(
                    label,
                    value=json.dumps(param_default or [], indent=2),
                    help=f"{param_description} (Enter as JSON array)",
                    height=150,
                )
                try:
                    param_values[param_name] = json.loads(json_input)
                except json.JSONDecodeError:
                    st.error(f"Invalid JSON for {param_name}")
                    param_values[param_name] = []
            elif param_type == "object":
                json_input = st.text_area(
                    label,
                    value=json.dumps(param_default or {}, indent=2),
                    help=f"{param_description} (Enter as JSON object)",
                    height=150,
                )
                try:
                    param_values[param_name] = json.loads(json_input)
                except json.JSONDecodeError:
                    st.error(f"Invalid JSON for {param_name}")
                    param_values[param_name] = {}
            else:  # string
                param_values[param_name] = st.text_area(
                    label,
                    value=param_default or "",
                    help=param_description,
                    height=100,
                )

    st.markdown("---")

    # Execution options
    col1, col2, col3 = st.columns(3)
    with col1:
        use_router = st.checkbox("Use Intelligent Routing", value=True)
    with col2:
        model_override = st.selectbox(
            "Model Override",
            options=["(Use Router)", "claude-3-haiku-20240307", "claude-sonnet-4-20250514", "claude-opus-4-20250514"],
            disabled=use_router,
        )
    with col3:
        max_tokens = st.number_input("Max Tokens", min_value=50, max_value=4000, value=1024)

    # Execute button
    if st.button("▶️ Execute Template", type="primary"):
        with st.spinner("Executing template..."):
            try:
                request_body = {
                    "parameters": param_values,
                    "use_router": use_router,
                    "max_tokens": max_tokens,
                }
                if not use_router and model_override != "(Use Router)":
                    request_body["model_override"] = model_override

                exec_response = httpx.post(
                    f"{api_url}/v1/templates/{selected_id}/execute",
                    json=request_body,
                    timeout=60.0,
                )

                if exec_response.status_code == 200:
                    result = exec_response.json()

                    # Display results
                    st.success("Template executed successfully!")

                    # Metrics row
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Model Used", result["model_used"].split("-")[-1][:10])
                    with col2:
                        st.metric("Latency", f"{result['latency_ms']}ms")
                    with col3:
                        st.metric("Tokens", f"{result['usage']['total_tokens']}")
                    with col4:
                        st.metric("Cost", f"${result['cost']['total_cost']:.4f}")

                    # Output
                    st.subheader("Output")
                    st.markdown(result["content"])

                    # Rendered prompts (expandable)
                    with st.expander("View Rendered Prompts"):
                        st.markdown("**System Prompt:**")
                        st.code(result["rendered_system_prompt"], language=None)
                        st.markdown("**User Prompt:**")
                        st.code(result["rendered_user_prompt"], language=None)

                    # Routing decision (if available)
                    if result.get("routing_decision"):
                        with st.expander("View Routing Decision"):
                            rd = result["routing_decision"]
                            st.json({
                                "selected_model": rd["selected_model"],
                                "complexity_score": rd["complexity_score"],
                                "task_type": rd["task_type"],
                                "reasoning": rd["reasoning"],
                            })

                else:
                    st.error(f"Execution failed: {exec_response.text}")

            except Exception as e:
                st.error(f"Error executing template: {e}")

    # Show template source
    with st.expander("View Template Source"):
        st.markdown("**System Prompt Template:**")
        st.code(template["system_prompt"], language="jinja2")
        st.markdown("**User Prompt Template:**")
        st.code(template["user_prompt"], language="jinja2")
