"""API routes for templates."""

from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from src.api.schemas.templates import (
    TemplateDetailResponse,
    TemplateExecuteRequest,
    TemplateExecuteResponse,
    TemplateListResponse,
    TemplateRenderRequest,
    TemplateRenderResponse,
)
from src.core.templates.engine import get_template_engine

router = APIRouter(prefix="/v1/templates", tags=["templates"])


@router.get(
    "",
    response_model=TemplateListResponse,
    summary="List available templates",
    description="Returns a list of all available prompt templates, optionally filtered by category.",
)
async def list_templates(
    category: Optional[str] = Query(
        default=None,
        description="Filter templates by category (e.g., 'retrieval', 'extraction', 'classification')",
    ),
) -> TemplateListResponse:
    """List available templates."""
    try:
        engine = get_template_engine()
        templates = engine.list_templates(category=category)

        return TemplateListResponse(
            templates=templates,
            total=len(templates),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list templates: {str(e)}")


@router.get(
    "/{template_id}",
    response_model=TemplateDetailResponse,
    summary="Get template details",
    description="Returns detailed information about a specific template, including parameters and example usage.",
)
async def get_template(template_id: str) -> TemplateDetailResponse:
    """Get template details by ID."""
    try:
        engine = get_template_engine()
        template = engine.get_template(template_id)

        if template is None:
            raise HTTPException(
                status_code=404,
                detail=f"Template '{template_id}' not found",
            )

        return TemplateDetailResponse.from_template(template)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get template: {str(e)}")


@router.post(
    "/{template_id}/render",
    response_model=TemplateRenderResponse,
    summary="Preview rendered template",
    description="Renders a template with the provided parameters without executing it. Useful for debugging and previewing.",
)
async def render_template(
    template_id: str,
    request: TemplateRenderRequest,
) -> TemplateRenderResponse:
    """Render a template without executing."""
    try:
        engine = get_template_engine()

        rendered = engine.render_template(
            template_id=template_id,
            parameters=request.parameters,
        )

        return TemplateRenderResponse(
            template_id=template_id,
            system_prompt=rendered.system_prompt,
            user_prompt=rendered.user_prompt,
            parameters_used=rendered.parameters_used,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to render template: {str(e)}")


@router.post(
    "/{template_id}/execute",
    response_model=TemplateExecuteResponse,
    summary="Execute a template",
    description="""
    Renders a template with the provided parameters and executes it with Claude.

    Supports:
    - Automatic model selection via intelligent routing
    - Model override to use a specific model
    - Custom temperature and max_tokens settings
    """,
)
async def execute_template(
    template_id: str,
    request: TemplateExecuteRequest,
) -> TemplateExecuteResponse:
    """Execute a template with parameters."""
    try:
        engine = get_template_engine()

        # First render to get the prompts for response
        rendered = engine.render_template(
            template_id=template_id,
            parameters=request.parameters,
        )

        # Execute the template
        result = engine.execute_template(
            template_id=template_id,
            parameters=request.parameters,
            model_override=request.model_override,
            use_router=request.use_router,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
        )

        return TemplateExecuteResponse(
            content=result.content,
            template_id=template_id,
            model_used=result.model_used,
            rendered_system_prompt=rendered.system_prompt,
            rendered_user_prompt=rendered.user_prompt,
            routing_decision=result.routing_decision,
            usage=result.usage,
            cost=result.cost,
            latency_ms=result.latency_ms,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to execute template: {str(e)}")
