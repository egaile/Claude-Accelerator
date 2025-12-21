"""API routes for templates."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from src.api.schemas.templates import (
    TemplateCreateRequest,
    TemplateCreateResponse,
    TemplateDeleteResponse,
    TemplateDetailResponse,
    TemplateExecuteRequest,
    TemplateExecuteResponse,
    TemplateListResponse,
    TemplateRenderRequest,
    TemplateRenderResponse,
    TemplateUpdateRequest,
    TemplateValidateRequest,
    TemplateValidateResponse,
)
from src.core.models import UsageRecord
from src.core.templates.engine import get_template_engine
from src.db.models import get_db
from src.db.repository import UsageRepository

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
    db: Session = Depends(get_db),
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

        # Record usage for metrics tracking
        usage_record = UsageRecord(
            request_id=str(uuid.uuid4()),
            model=result.model_used,
            template_id=template_id,
            task_type=result.routing_decision.task_type if result.routing_decision else None,
            input_tokens=result.usage.input_tokens,
            output_tokens=result.usage.output_tokens,
            latency_ms=result.latency_ms,
            input_cost=result.cost.input_cost,
            output_cost=result.cost.output_cost,
            total_cost=result.cost.total_cost,
            complexity_score=result.routing_decision.complexity_score if result.routing_decision else None,
        )
        repo = UsageRepository(db)
        repo.create(usage_record)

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
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to execute template: {str(e)}")


@router.post(
    "/validate",
    response_model=TemplateValidateResponse,
    summary="Validate template syntax",
    description="Validate template prompts and parameters without saving. Useful for live validation in template builders.",
)
async def validate_template(
    request: TemplateValidateRequest,
) -> TemplateValidateResponse:
    """Validate template syntax without saving."""
    try:
        engine = get_template_engine()

        # Convert parameters to dict format
        params = [
            {
                "name": p.name,
                "type": p.type,
                "required": p.required,
                "default": p.default,
                "description": p.description,
                "options": p.options,
            }
            for p in request.parameters
        ]

        valid, errors, warnings, rendered_preview = engine.validate_template_syntax(
            system_prompt=request.system_prompt,
            user_prompt=request.user_prompt,
            parameters=params,
            test_values=request.test_values,
        )

        return TemplateValidateResponse(
            valid=valid,
            errors=errors,
            warnings=warnings,
            rendered_preview=rendered_preview,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Validation error: {str(e)}")


@router.post(
    "",
    response_model=TemplateCreateResponse,
    summary="Create a new template",
    description="Create a new custom template. Custom templates are stored separately from built-in templates.",
)
async def create_template(
    request: TemplateCreateRequest,
) -> TemplateCreateResponse:
    """Create a new custom template."""
    try:
        engine = get_template_engine()

        # Convert parameters to dict format
        params = [
            {
                "name": p.name,
                "type": p.type,
                "required": p.required,
                "default": p.default,
                "description": p.description,
                "options": p.options,
            }
            for p in request.parameters
        ]

        engine.save_template(
            template_id=request.id,
            name=request.name,
            description=request.description,
            category=request.category,
            recommended_model=request.recommended_model,
            version=request.version,
            parameters=params,
            system_prompt=request.system_prompt,
            user_prompt=request.user_prompt,
            example_usage=request.example_usage,
        )

        return TemplateCreateResponse(
            success=True,
            template_id=request.id,
            message=f"Template '{request.id}' created successfully",
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create template: {str(e)}")


@router.put(
    "/{template_id}",
    response_model=TemplateDetailResponse,
    summary="Update a template",
    description="Update an existing custom template. Built-in templates cannot be modified.",
)
async def update_template(
    template_id: str,
    request: TemplateUpdateRequest,
) -> TemplateDetailResponse:
    """Update an existing custom template."""
    try:
        engine = get_template_engine()

        # Convert parameters to dict format if provided
        params = None
        if request.parameters is not None:
            params = [
                {
                    "name": p.name,
                    "type": p.type,
                    "required": p.required,
                    "default": p.default,
                    "description": p.description,
                    "options": p.options,
                }
                for p in request.parameters
            ]

        updated = engine.update_template(
            template_id=template_id,
            name=request.name,
            description=request.description,
            category=request.category,
            recommended_model=request.recommended_model,
            version=request.version,
            parameters=params,
            system_prompt=request.system_prompt,
            user_prompt=request.user_prompt,
            example_usage=request.example_usage,
        )

        return TemplateDetailResponse.from_template(updated)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update template: {str(e)}")


@router.delete(
    "/{template_id}",
    response_model=TemplateDeleteResponse,
    summary="Delete a template",
    description="Delete a custom template. Built-in templates cannot be deleted.",
)
async def delete_template(template_id: str) -> TemplateDeleteResponse:
    """Delete a custom template."""
    try:
        engine = get_template_engine()
        engine.delete_template(template_id)

        return TemplateDeleteResponse(
            success=True,
            template_id=template_id,
            message=f"Template '{template_id}' deleted successfully",
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete template: {str(e)}")
