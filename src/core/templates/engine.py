"""Template engine for prompt rendering and execution."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from jinja2 import Environment, BaseLoader, TemplateError

from src.config import get_settings
from src.core.clients.anthropic import get_anthropic_client
from src.core.models import (
    CompleteResponse,
    CostEstimate,
    RenderedPrompt,
    Template,
    TemplateMetadata,
    TemplateParameter,
    TokenUsage,
)
from src.core.router.selector import select_model
from src.core.models import RoutingRequest


class StringLoader(BaseLoader):
    """Jinja2 loader for string templates."""

    def get_source(self, environment: Environment, template: str) -> tuple[str, str, callable]:
        return template, None, lambda: True


class TemplateEngine:
    """Engine for loading, rendering, and executing prompt templates."""

    def __init__(self, templates_dir: Optional[str] = None) -> None:
        """Initialize the template engine.

        Args:
            templates_dir: Directory containing template YAML files.
                          Defaults to 'templates/' in project root.
        """
        if templates_dir is None:
            # Default to templates/ directory relative to project root
            project_root = Path(__file__).parent.parent.parent.parent
            templates_dir = str(project_root / "templates")

        self.templates_dir = Path(templates_dir)
        self._templates_cache: dict[str, Template] = {}
        self._jinja_env = Environment(loader=StringLoader())

        # Add custom filters
        self._jinja_env.filters["tojson"] = self._tojson_filter

    @staticmethod
    def _tojson_filter(value: Any, indent: int = 2) -> str:
        """Convert value to JSON string."""
        import json
        return json.dumps(value, indent=indent, default=str)

    def _load_template_file(self, template_path: Path) -> Template:
        """Load a template from a YAML file.

        Args:
            template_path: Path to the template YAML file

        Returns:
            Parsed Template object
        """
        with open(template_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        # Parse metadata
        metadata_data = data.get("metadata", {})
        metadata = TemplateMetadata(
            id=metadata_data.get("id", template_path.stem),
            name=metadata_data.get("name", template_path.stem),
            description=metadata_data.get("description"),
            category=metadata_data.get("category", "general"),
            recommended_model=metadata_data.get("recommended_model", "claude-sonnet-4-20250514"),
            version=metadata_data.get("version", "1.0"),
            author=metadata_data.get("author"),
        )

        # Parse parameters
        parameters = []
        for param_data in data.get("parameters", []):
            param = TemplateParameter(
                name=param_data.get("name"),
                type=param_data.get("type", "string"),
                required=param_data.get("required", True),
                default=param_data.get("default"),
                description=param_data.get("description"),
                options=param_data.get("options"),
            )
            parameters.append(param)

        return Template(
            metadata=metadata,
            parameters=parameters,
            system_prompt=data.get("system_prompt", ""),
            user_prompt=data.get("user_prompt", ""),
            example_usage=data.get("example_usage"),
        )

    def _load_all_templates(self) -> None:
        """Load all templates from the templates directory."""
        if not self.templates_dir.exists():
            return

        for yaml_file in self.templates_dir.glob("*.yaml"):
            try:
                template = self._load_template_file(yaml_file)
                self._templates_cache[template.metadata.id] = template
            except Exception as e:
                # Log error but continue loading other templates
                print(f"Error loading template {yaml_file}: {e}")

    def list_templates(self, category: Optional[str] = None) -> list[TemplateMetadata]:
        """List available templates.

        Args:
            category: Optional category filter

        Returns:
            List of template metadata
        """
        if not self._templates_cache:
            self._load_all_templates()

        templates = list(self._templates_cache.values())

        if category:
            templates = [t for t in templates if t.metadata.category == category]

        return [t.metadata for t in templates]

    def get_template(self, template_id: str) -> Optional[Template]:
        """Get a template by ID.

        Args:
            template_id: Template identifier

        Returns:
            Template if found, None otherwise
        """
        if not self._templates_cache:
            self._load_all_templates()

        return self._templates_cache.get(template_id)

    def validate_parameters(
        self,
        template: Template,
        parameters: dict[str, Any],
    ) -> list[str]:
        """Validate parameters against template definition.

        Args:
            template: The template to validate against
            parameters: Parameters to validate

        Returns:
            List of validation errors (empty if valid)
        """
        errors = []

        for param in template.parameters:
            value = parameters.get(param.name)

            # Check required parameters
            if param.required and value is None and param.default is None:
                errors.append(f"Required parameter '{param.name}' is missing")
                continue

            if value is not None:
                # Type validation
                if param.type == "string" and not isinstance(value, str):
                    errors.append(f"Parameter '{param.name}' must be a string")
                elif param.type == "list" and not isinstance(value, list):
                    errors.append(f"Parameter '{param.name}' must be a list")
                elif param.type == "object" and not isinstance(value, dict):
                    errors.append(f"Parameter '{param.name}' must be an object")
                elif param.type == "boolean" and not isinstance(value, bool):
                    errors.append(f"Parameter '{param.name}' must be a boolean")
                elif param.type == "enum" and param.options:
                    if value not in param.options:
                        errors.append(
                            f"Parameter '{param.name}' must be one of: {param.options}"
                        )

        return errors

    def render_template(
        self,
        template_id: str,
        parameters: dict[str, Any],
    ) -> RenderedPrompt:
        """Render a template with provided parameters.

        Args:
            template_id: Template identifier
            parameters: Parameters for template rendering

        Returns:
            RenderedPrompt with system and user prompts

        Raises:
            ValueError: If template not found or validation fails
        """
        template = self.get_template(template_id)
        if template is None:
            raise ValueError(f"Template '{template_id}' not found")

        # Apply defaults
        render_params = {}
        for param in template.parameters:
            if param.name in parameters:
                render_params[param.name] = parameters[param.name]
            elif param.default is not None:
                render_params[param.name] = param.default

        # Validate
        errors = self.validate_parameters(template, render_params)
        if errors:
            raise ValueError(f"Parameter validation failed: {'; '.join(errors)}")

        # Render with Jinja2
        try:
            system_template = self._jinja_env.from_string(template.system_prompt)
            user_template = self._jinja_env.from_string(template.user_prompt)

            rendered_system = system_template.render(**render_params)
            rendered_user = user_template.render(**render_params)
        except TemplateError as e:
            raise ValueError(f"Template rendering failed: {e}")

        return RenderedPrompt(
            system_prompt=rendered_system.strip(),
            user_prompt=rendered_user.strip(),
            template_id=template_id,
            parameters_used=render_params,
        )

    def execute_template(
        self,
        template_id: str,
        parameters: dict[str, Any],
        model_override: Optional[str] = None,
        use_router: bool = True,
        max_tokens: Optional[int] = None,
        temperature: float = 1.0,
    ) -> CompleteResponse:
        """Render and execute a template.

        Args:
            template_id: Template identifier
            parameters: Parameters for template rendering
            model_override: Optional model to use (bypasses router)
            use_router: Whether to use intelligent routing
            max_tokens: Maximum tokens for response
            temperature: Sampling temperature

        Returns:
            CompleteResponse with generated content and metadata
        """
        template = self.get_template(template_id)
        if template is None:
            raise ValueError(f"Template '{template_id}' not found")

        # Render the template
        rendered = self.render_template(template_id, parameters)

        # Determine model
        routing_decision = None
        if model_override:
            model = model_override
        elif use_router:
            # Use routing to select model
            settings = get_settings()
            routing_request = RoutingRequest(
                prompt=rendered.user_prompt,
                system_prompt=rendered.system_prompt,
                max_tokens=max_tokens or settings.default_max_tokens,
            )
            routing_decision = select_model(routing_request)
            model = routing_decision.selected_model
        else:
            model = template.metadata.recommended_model

        # Execute
        client = get_anthropic_client()
        settings = get_settings()

        result = client.complete(
            prompt=rendered.user_prompt,
            model=model,
            system_prompt=rendered.system_prompt,
            max_tokens=max_tokens or settings.default_max_tokens,
            temperature=temperature,
        )

        return CompleteResponse(
            content=result["content"],
            model_used=result["model"],
            routing_decision=routing_decision,
            usage=result["usage"],
            cost=result["cost"],
            latency_ms=result["latency_ms"],
        )


# Singleton instance
_engine: Optional[TemplateEngine] = None


def get_template_engine() -> TemplateEngine:
    """Get or create the template engine singleton."""
    global _engine
    if _engine is None:
        _engine = TemplateEngine()
    return _engine
