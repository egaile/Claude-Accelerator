"""API schemas for template endpoints."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from src.core.models import (
    CostEstimate,
    RoutingDecision,
    Template,
    TemplateMetadata,
    TemplateParameter,
    TokenUsage,
)


class TemplateListResponse(BaseModel):
    """Response body for GET /v1/templates."""

    templates: list[TemplateMetadata] = Field(description="List of available templates")
    total: int = Field(description="Total number of templates")


class TemplateDetailResponse(BaseModel):
    """Response body for GET /v1/templates/{id}."""

    metadata: TemplateMetadata = Field(description="Template metadata")
    parameters: list[TemplateParameter] = Field(description="Template parameters")
    system_prompt: str = Field(description="System prompt template (Jinja2)")
    user_prompt: str = Field(description="User prompt template (Jinja2)")
    example_usage: Optional[dict[str, Any]] = Field(
        default=None,
        description="Example usage with sample values",
    )

    @classmethod
    def from_template(cls, template: Template) -> "TemplateDetailResponse":
        """Create response from template."""
        return cls(
            metadata=template.metadata,
            parameters=template.parameters,
            system_prompt=template.system_prompt,
            user_prompt=template.user_prompt,
            example_usage=template.example_usage,
        )


class TemplateExecuteRequest(BaseModel):
    """Request body for POST /v1/templates/{id}/execute."""

    parameters: dict[str, Any] = Field(
        description="Parameters to fill in the template"
    )
    model_override: Optional[str] = Field(
        default=None,
        description="Override the recommended model",
    )
    use_router: bool = Field(
        default=True,
        description="Use intelligent routing to select model",
    )
    max_tokens: Optional[int] = Field(
        default=None,
        ge=1,
        description="Maximum tokens for response (uses template default if not specified)",
    )
    temperature: float = Field(
        default=1.0,
        ge=0.0,
        le=2.0,
        description="Sampling temperature",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "parameters": {
                        "content": "I love this product! It's amazing.",
                        "categories": [
                            {"name": "positive", "description": "Positive sentiment"},
                            {"name": "negative", "description": "Negative sentiment"},
                            {"name": "neutral", "description": "Neutral sentiment"},
                        ],
                    }
                },
                {
                    "parameters": {
                        "input_text": "John Smith, CEO of Acme Corp, signed the deal on January 15, 2024.",
                        "schema": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"},
                                "title": {"type": "string"},
                                "company": {"type": "string"},
                                "date": {"type": "string"},
                            },
                        },
                    },
                    "model_override": "claude-3-haiku-20240307",
                },
            ]
        }
    }


class TemplateExecuteResponse(BaseModel):
    """Response body for POST /v1/templates/{id}/execute."""

    content: str = Field(description="Generated content")
    template_id: str = Field(description="Template that was executed")
    model_used: str = Field(description="Model that generated the response")
    rendered_system_prompt: str = Field(
        description="Rendered system prompt (for debugging)"
    )
    rendered_user_prompt: str = Field(
        description="Rendered user prompt (for debugging)"
    )
    routing_decision: Optional[RoutingDecision] = Field(
        default=None,
        description="Routing decision details (if routing was used)",
    )
    usage: TokenUsage = Field(description="Token usage statistics")
    cost: CostEstimate = Field(description="Cost for this request")
    latency_ms: int = Field(description="Response latency in milliseconds")


class TemplateRenderRequest(BaseModel):
    """Request body for POST /v1/templates/{id}/render (preview only)."""

    parameters: dict[str, Any] = Field(
        description="Parameters to fill in the template"
    )


class TemplateRenderResponse(BaseModel):
    """Response body for POST /v1/templates/{id}/render."""

    template_id: str = Field(description="Template that was rendered")
    system_prompt: str = Field(description="Rendered system prompt")
    user_prompt: str = Field(description="Rendered user prompt")
    parameters_used: dict[str, Any] = Field(
        description="Parameters used (including defaults)"
    )
