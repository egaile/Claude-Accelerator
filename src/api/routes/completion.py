"""API routes for completion."""

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.api.schemas.completion import CompleteRequest, CompleteResponse
from src.config import get_settings
from src.core.clients.anthropic import get_anthropic_client
from src.core.models import RoutingRequest, UsageRecord
from src.core.router.selector import select_model
from src.db.models import get_db
from src.db.repository import UsageRepository

router = APIRouter(prefix="/v1", tags=["completion"])


@router.post(
    "/complete",
    response_model=CompleteResponse,
    summary="Execute completion with optional auto-routing",
    description="""
    Executes a completion request using Claude.

    If no model is specified, uses intelligent routing to automatically select
    the optimal model based on task complexity and constraints.

    Supports:
    - Explicit model selection (bypass routing)
    - Automatic model routing based on complexity
    - Routing constraints (latency, cost, quality)
    - Custom system prompts
    """,
)
async def complete(
    request: CompleteRequest,
    db: Session = Depends(get_db),
) -> CompleteResponse:
    """Execute a completion request."""
    try:
        settings = get_settings()
        client = get_anthropic_client()

        # Determine model
        routing_decision = None
        if request.model:
            # Explicit model specified
            model = request.model
        else:
            # Use routing
            routing_request = RoutingRequest(
                prompt=request.prompt,
                system_prompt=request.system_prompt,
                max_tokens=request.max_tokens,
                constraints=request.routing_constraints,
            )
            routing_decision = select_model(routing_request)
            model = routing_decision.selected_model

        # Execute completion
        result = await client.complete_async(
            prompt=request.prompt,
            model=model,
            system_prompt=request.system_prompt,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
        )

        # Record usage for metrics tracking
        usage_record = UsageRecord(
            request_id=str(uuid.uuid4()),
            model=result["model"],
            task_type=routing_decision.task_type if routing_decision else None,
            input_tokens=result["usage"].input_tokens,
            output_tokens=result["usage"].output_tokens,
            latency_ms=result["latency_ms"],
            input_cost=result["cost"].input_cost,
            output_cost=result["cost"].output_cost,
            total_cost=result["cost"].total_cost,
            complexity_score=routing_decision.complexity_score if routing_decision else None,
        )
        repo = UsageRepository(db)
        repo.create(usage_record)

        return CompleteResponse(
            content=result["content"],
            model_used=result["model"],
            routing_decision=routing_decision,
            usage=result["usage"],
            cost=result["cost"],
            latency_ms=result["latency_ms"],
        )

    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Completion failed: {str(e)}")
