"""Core data models for the Claude Partner Accelerator."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class TaskType(str, Enum):
    """Types of tasks that can be routed."""

    CLASSIFICATION = "classification"
    EXTRACTION = "extraction"
    SUMMARIZATION = "summarization"
    GENERATION = "generation"
    CODE = "code"
    REASONING = "reasoning"
    CONVERSATION = "conversation"
    TRANSLATION = "translation"


class ModelTier(str, Enum):
    """Available Claude model tiers."""

    HAIKU = "haiku"
    SONNET = "sonnet"
    OPUS = "opus"


# Model identifiers
CLAUDE_MODELS = {
    ModelTier.HAIKU: "claude-3-haiku-20240307",
    ModelTier.SONNET: "claude-sonnet-4-20250514",
    ModelTier.OPUS: "claude-opus-4-20250514",
}


# Model pricing per 1K tokens (in USD)
MODEL_PRICING = {
    "claude-3-haiku-20240307": {
        "input_per_1k": 0.00025,
        "output_per_1k": 0.00125,
        "context_window": 200000,
        "avg_latency_ms": 300,
    },
    "claude-sonnet-4-20250514": {
        "input_per_1k": 0.003,
        "output_per_1k": 0.015,
        "context_window": 200000,
        "avg_latency_ms": 800,
    },
    "claude-opus-4-20250514": {
        "input_per_1k": 0.015,
        "output_per_1k": 0.075,
        "context_window": 200000,
        "avg_latency_ms": 1500,
    },
}


class CostEstimate(BaseModel):
    """Estimated cost for a request."""

    input_cost: float = Field(description="Cost for input tokens in USD")
    output_cost: float = Field(description="Cost for output tokens in USD")
    total_cost: float = Field(description="Total estimated cost in USD")
    currency: str = "USD"

    @classmethod
    def calculate(
        cls, model: str, input_tokens: int, output_tokens: int
    ) -> "CostEstimate":
        """Calculate cost estimate for given model and token counts."""
        pricing = MODEL_PRICING.get(model)
        if pricing is None:
            # Default to Sonnet pricing if model not found
            pricing = MODEL_PRICING["claude-sonnet-4-20250514"]

        input_cost = (input_tokens / 1000) * pricing["input_per_1k"]
        output_cost = (output_tokens / 1000) * pricing["output_per_1k"]

        return cls(
            input_cost=round(input_cost, 6),
            output_cost=round(output_cost, 6),
            total_cost=round(input_cost + output_cost, 6),
        )


class TokenUsage(BaseModel):
    """Token usage for a request."""

    input_tokens: int = Field(ge=0, description="Number of input tokens")
    output_tokens: int = Field(ge=0, description="Number of output tokens")
    total_tokens: int = Field(ge=0, description="Total tokens used")

    @classmethod
    def from_counts(cls, input_tokens: int, output_tokens: int) -> "TokenUsage":
        """Create TokenUsage from input and output counts."""
        return cls(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=input_tokens + output_tokens,
        )


class RoutingConstraints(BaseModel):
    """Constraints for model routing decisions."""

    max_latency_ms: Optional[int] = Field(
        default=None,
        ge=100,
        description="Maximum acceptable latency in milliseconds",
    )
    max_cost_per_request: Optional[float] = Field(
        default=None,
        ge=0,
        description="Maximum cost per request in USD",
    )
    require_highest_quality: bool = Field(
        default=False,
        description="Force selection of highest quality model",
    )
    preferred_models: Optional[list[str]] = Field(
        default=None,
        description="List of preferred models to consider",
    )
    excluded_models: Optional[list[str]] = Field(
        default=None,
        description="List of models to exclude from selection",
    )


class RoutingRequest(BaseModel):
    """Request for model routing recommendation."""

    prompt: str = Field(description="User prompt")
    system_prompt: Optional[str] = Field(
        default=None,
        description="System prompt",
    )
    max_tokens: Optional[int] = Field(
        default=None,
        ge=1,
        description="Maximum tokens for response",
    )
    task_type: Optional[TaskType] = Field(
        default=None,
        description="Task type (auto-detected if not provided)",
    )
    constraints: Optional[RoutingConstraints] = Field(
        default=None,
        description="Routing constraints",
    )


class ModelAlternative(BaseModel):
    """Alternative model recommendation."""

    model: str = Field(description="Model identifier")
    trade_off: str = Field(description="Description of trade-off vs recommended model")
    estimated_cost: CostEstimate
    estimated_latency_ms: int


class RoutingDecision(BaseModel):
    """Result of model routing decision."""

    selected_model: str = Field(description="Recommended model identifier")
    complexity_score: float = Field(
        ge=0.0,
        le=1.0,
        description="Task complexity score (0.0-1.0)",
    )
    task_type: TaskType = Field(description="Detected or specified task type")
    reasoning: str = Field(description="Explanation for model selection")
    estimated_cost: CostEstimate
    estimated_latency_ms: int = Field(ge=0, description="Estimated latency in milliseconds")
    alternatives: list[ModelAlternative] = Field(
        default_factory=list,
        description="Alternative model options with trade-offs",
    )


class CompleteRequest(BaseModel):
    """Request for completion with optional routing."""

    prompt: str = Field(description="User prompt")
    system_prompt: Optional[str] = Field(
        default=None,
        description="System prompt",
    )
    model: Optional[str] = Field(
        default=None,
        description="Model to use (if not provided, uses router)",
    )
    max_tokens: int = Field(default=1024, ge=1, description="Maximum tokens for response")
    temperature: float = Field(default=1.0, ge=0.0, le=2.0, description="Sampling temperature")
    routing_constraints: Optional[RoutingConstraints] = Field(
        default=None,
        description="Constraints for routing decision",
    )
    stream: bool = Field(default=False, description="Enable streaming response")


class CompleteResponse(BaseModel):
    """Response from completion endpoint."""

    content: str = Field(description="Generated content")
    model_used: str = Field(description="Model that generated the response")
    routing_decision: Optional[RoutingDecision] = Field(
        default=None,
        description="Routing decision if auto-routing was used",
    )
    usage: TokenUsage
    cost: CostEstimate
    latency_ms: int = Field(ge=0, description="Actual latency in milliseconds")


class TemplateParameter(BaseModel):
    """Parameter definition for a template."""

    name: str = Field(description="Parameter name")
    type: str = Field(description="Parameter type (string, list, object, enum, boolean)")
    required: bool = Field(default=True, description="Whether parameter is required")
    default: Optional[Any] = Field(default=None, description="Default value")
    description: Optional[str] = Field(default=None, description="Parameter description")
    options: Optional[list[str]] = Field(
        default=None,
        description="Available options for enum type",
    )


class TemplateMetadata(BaseModel):
    """Metadata for a prompt template."""

    id: str = Field(description="Unique template identifier")
    name: str = Field(description="Human-readable template name")
    description: Optional[str] = Field(default=None, description="Template description")
    category: str = Field(description="Template category")
    recommended_model: str = Field(description="Recommended model for this template")
    version: str = Field(default="1.0", description="Template version")
    author: Optional[str] = Field(default=None, description="Template author")


class Template(BaseModel):
    """Complete prompt template definition."""

    metadata: TemplateMetadata
    parameters: list[TemplateParameter] = Field(default_factory=list)
    system_prompt: str = Field(description="System prompt template")
    user_prompt: str = Field(description="User prompt template")
    example_usage: Optional[dict[str, Any]] = Field(
        default=None,
        description="Example usage with sample values",
    )


class RenderedPrompt(BaseModel):
    """Result of template rendering."""

    system_prompt: str = Field(description="Rendered system prompt")
    user_prompt: str = Field(description="Rendered user prompt")
    template_id: str = Field(description="Source template ID")
    parameters_used: dict[str, Any] = Field(description="Parameters used for rendering")


class UsageRecord(BaseModel):
    """Record of API usage for tracking and billing."""

    id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    request_id: str
    model: str
    task_type: Optional[TaskType] = None
    template_id: Optional[str] = None

    # Token counts
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)

    # Performance
    latency_ms: int = Field(ge=0)
    time_to_first_token_ms: Optional[int] = Field(default=None, ge=0)

    # Cost
    input_cost: float = Field(ge=0)
    output_cost: float = Field(ge=0)
    total_cost: float = Field(ge=0)

    # Routing
    router_decision: Optional[str] = None
    complexity_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)

    # Quality (if evaluated)
    quality_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)
