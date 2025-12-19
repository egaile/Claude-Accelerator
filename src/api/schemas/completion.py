"""API schemas for completion endpoints."""

from typing import Optional

from pydantic import BaseModel, Field

from src.core.models import (
    CostEstimate,
    RoutingConstraints,
    RoutingDecision,
    TokenUsage,
)


class CompleteRequest(BaseModel):
    """Request body for /v1/complete endpoint."""

    prompt: str = Field(description="The user prompt")
    system_prompt: Optional[str] = Field(
        default=None,
        description="Optional system prompt",
    )
    model: Optional[str] = Field(
        default=None,
        description="Model to use (if not provided, uses intelligent routing)",
    )
    max_tokens: int = Field(
        default=1024,
        ge=1,
        le=100000,
        description="Maximum tokens for the response",
    )
    temperature: float = Field(
        default=1.0,
        ge=0.0,
        le=2.0,
        description="Sampling temperature",
    )
    routing_constraints: Optional[RoutingConstraints] = Field(
        default=None,
        description="Constraints for routing decision (only used when model not specified)",
    )
    stream: bool = Field(
        default=False,
        description="Enable streaming response (not yet implemented)",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "prompt": "What is the capital of France?",
                    "max_tokens": 100,
                },
                {
                    "prompt": "Write a haiku about programming",
                    "model": "claude-3-haiku-20240307",
                    "max_tokens": 50,
                    "temperature": 0.7,
                },
                {
                    "prompt": "Explain the Theory of Relativity in simple terms",
                    "system_prompt": "You are a physics teacher explaining to a 10-year-old.",
                    "max_tokens": 500,
                },
            ]
        }
    }


class CompleteResponse(BaseModel):
    """Response body for /v1/complete endpoint."""

    content: str = Field(description="Generated content")
    model_used: str = Field(description="Model that generated the response")
    routing_decision: Optional[RoutingDecision] = Field(
        default=None,
        description="Routing decision details (if auto-routing was used)",
    )
    usage: TokenUsage = Field(description="Token usage statistics")
    cost: CostEstimate = Field(description="Cost for this request")
    latency_ms: int = Field(description="Response latency in milliseconds")
