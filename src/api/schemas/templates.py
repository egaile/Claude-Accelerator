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


class TemplateParameterInput(BaseModel):
    """Input schema for template parameters."""

    name: str = Field(description="Parameter name (used in template)")
    type: str = Field(
        default="string",
        description="Parameter type: string, list, object, boolean, enum",
    )
    required: bool = Field(default=True, description="Whether parameter is required")
    default: Optional[Any] = Field(default=None, description="Default value")
    description: Optional[str] = Field(default=None, description="Parameter description")
    options: Optional[list[str]] = Field(
        default=None, description="Options for enum type"
    )


class TemplateCreateRequest(BaseModel):
    """Request body for POST /v1/templates (create template)."""

    id: str = Field(
        description="Unique template identifier (e.g., 'my_template_v1')",
        pattern=r"^[a-z][a-z0-9_]*$",
    )
    name: str = Field(description="Display name for the template")
    description: Optional[str] = Field(default=None, description="Template description")
    category: str = Field(
        default="custom", description="Template category (e.g., 'extraction', 'classification')"
    )
    recommended_model: str = Field(
        default="claude-sonnet-4-20250514",
        description="Recommended model for this template",
    )
    version: str = Field(default="1.0", description="Template version")
    parameters: list[TemplateParameterInput] = Field(
        default_factory=list, description="Template parameters"
    )
    system_prompt: str = Field(description="System prompt (Jinja2 template)")
    user_prompt: str = Field(description="User prompt (Jinja2 template)")
    example_usage: Optional[dict[str, Any]] = Field(
        default=None, description="Example usage with sample values"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "sentiment_analysis_v1",
                    "name": "Sentiment Analysis",
                    "description": "Analyze the sentiment of text",
                    "category": "classification",
                    "recommended_model": "claude-3-haiku-20240307",
                    "parameters": [
                        {
                            "name": "text",
                            "type": "string",
                            "required": True,
                            "description": "Text to analyze",
                        }
                    ],
                    "system_prompt": "You are a sentiment analysis expert.",
                    "user_prompt": "Analyze the sentiment of: {{ text }}",
                }
            ]
        }
    }


class TemplateUpdateRequest(BaseModel):
    """Request body for PUT /v1/templates/{id} (update template)."""

    name: Optional[str] = Field(default=None, description="Display name")
    description: Optional[str] = Field(default=None, description="Template description")
    category: Optional[str] = Field(default=None, description="Template category")
    recommended_model: Optional[str] = Field(
        default=None, description="Recommended model"
    )
    version: Optional[str] = Field(default=None, description="Template version")
    parameters: Optional[list[TemplateParameterInput]] = Field(
        default=None, description="Template parameters"
    )
    system_prompt: Optional[str] = Field(default=None, description="System prompt")
    user_prompt: Optional[str] = Field(default=None, description="User prompt")
    example_usage: Optional[dict[str, Any]] = Field(
        default=None, description="Example usage"
    )


class TemplateValidateRequest(BaseModel):
    """Request body for POST /v1/templates/validate."""

    system_prompt: str = Field(description="System prompt to validate")
    user_prompt: str = Field(description="User prompt to validate")
    parameters: list[TemplateParameterInput] = Field(
        default_factory=list, description="Parameters to validate against"
    )
    test_values: Optional[dict[str, Any]] = Field(
        default=None, description="Test values for rendering preview"
    )


class TemplateValidateResponse(BaseModel):
    """Response body for POST /v1/templates/validate."""

    valid: bool = Field(description="Whether the template is valid")
    errors: list[str] = Field(default_factory=list, description="Validation errors")
    warnings: list[str] = Field(default_factory=list, description="Validation warnings")
    rendered_preview: Optional[dict[str, str]] = Field(
        default=None,
        description="Preview of rendered prompts (if test_values provided)",
    )


class TemplateCreateResponse(BaseModel):
    """Response body for POST /v1/templates."""

    success: bool = Field(description="Whether creation was successful")
    template_id: str = Field(description="Created template ID")
    message: str = Field(description="Status message")


class TemplateDeleteResponse(BaseModel):
    """Response body for DELETE /v1/templates/{id}."""

    success: bool = Field(description="Whether deletion was successful")
    template_id: str = Field(description="Deleted template ID")
    message: str = Field(description="Status message")
