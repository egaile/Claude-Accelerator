"""API schemas for routing endpoints."""

from typing import Any, Optional

from pydantic import BaseModel, Field

from src.core.models import (
    CostEstimate,
    ModelAlternative,
    RoutingConstraints,
    RoutingDecision,
    TaskType,
)


class RouteRequest(BaseModel):
    """Request body for /v1/route endpoint."""

    prompt: str = Field(description="The user prompt to route")
    system_prompt: Optional[str] = Field(
        default=None,
        description="Optional system prompt for context",
    )
    max_tokens: Optional[int] = Field(
        default=None,
        ge=1,
        description="Expected maximum tokens for the response",
    )
    task_type: Optional[TaskType] = Field(
        default=None,
        description="Task type (auto-detected if not provided)",
    )
    constraints: Optional[RoutingConstraints] = Field(
        default=None,
        description="Routing constraints (latency, cost, quality)",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "prompt": "Classify this email as spam or not spam: 'You have won a million dollars!'",
                    "max_tokens": 100,
                },
                {
                    "prompt": "Analyze the trade-offs between microservices and monolithic architectures for a startup.",
                    "system_prompt": "You are a software architect with 20 years of experience.",
                    "max_tokens": 2000,
                    "constraints": {
                        "max_latency_ms": 2000,
                    },
                },
            ]
        }
    }


class RouteResponse(BaseModel):
    """Response body for /v1/route endpoint."""

    recommended_model: str = Field(description="Recommended model identifier")
    complexity_score: float = Field(
        ge=0.0,
        le=1.0,
        description="Task complexity score (0.0-1.0)",
    )
    detected_task_type: TaskType = Field(description="Detected or provided task type")
    reasoning: str = Field(description="Explanation for model selection")
    estimated_cost: CostEstimate = Field(description="Estimated cost for the request")
    estimated_latency_ms: int = Field(description="Estimated latency in milliseconds")
    alternatives: list[ModelAlternative] = Field(
        default_factory=list,
        description="Alternative model options with trade-offs",
    )

    @classmethod
    def from_decision(cls, decision: RoutingDecision) -> "RouteResponse":
        """Create response from routing decision."""
        return cls(
            recommended_model=decision.selected_model,
            complexity_score=decision.complexity_score,
            detected_task_type=decision.task_type,
            reasoning=decision.reasoning,
            estimated_cost=decision.estimated_cost,
            estimated_latency_ms=decision.estimated_latency_ms,
            alternatives=decision.alternatives,
        )
