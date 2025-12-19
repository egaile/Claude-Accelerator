"""API routes for model routing."""

from fastapi import APIRouter, HTTPException

from src.api.schemas.routing import RouteRequest, RouteResponse
from src.core.models import RoutingRequest
from src.core.router.selector import select_model

router = APIRouter(prefix="/v1", tags=["routing"])


@router.post(
    "/route",
    response_model=RouteResponse,
    summary="Get model routing recommendation",
    description="""
    Analyzes the input prompt and returns a recommendation for which Claude model to use.

    The routing decision is based on:
    - Task complexity (input length, instruction complexity, domain specificity)
    - Task type (classification, extraction, reasoning, etc.)
    - Any specified constraints (latency, cost, quality requirements)

    Returns the recommended model, reasoning, estimated cost, and alternative options.
    """,
)
async def route_request(request: RouteRequest) -> RouteResponse:
    """Get model routing recommendation for a prompt."""
    try:
        # Convert to internal routing request
        routing_request = RoutingRequest(
            prompt=request.prompt,
            system_prompt=request.system_prompt,
            max_tokens=request.max_tokens,
            task_type=request.task_type,
            constraints=request.constraints,
        )

        # Get routing decision
        decision = select_model(routing_request)

        return RouteResponse.from_decision(decision)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Routing failed: {str(e)}")
