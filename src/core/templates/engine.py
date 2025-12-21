"""Template engine for prompt rendering and execution."""

from __future__ import annotations

import logging
import os
import re
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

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


# Directory for custom user-created templates
CUSTOM_TEMPLATES_DIR = "custom"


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
        self._cache_lock = threading.RLock()  # Thread-safe cache access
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
        """Load all templates from the templates directory and custom subdirectory."""
        if not self.templates_dir.exists():
            return

        # Load built-in templates from root templates directory
        for yaml_file in self.templates_dir.glob("*.yaml"):
            try:
                template = self._load_template_file(yaml_file)
                with self._cache_lock:
                    self._templates_cache[template.metadata.id] = template
            except Exception as e:
                # Log error but continue loading other templates
                logger.warning(f"Error loading template {yaml_file}: {e}")

        # Load custom templates from custom subdirectory
        custom_dir = self.templates_dir / CUSTOM_TEMPLATES_DIR
        if custom_dir.exists():
            for yaml_file in custom_dir.glob("*.yaml"):
                try:
                    template = self._load_template_file(yaml_file)
                    with self._cache_lock:
                        self._templates_cache[template.metadata.id] = template
                except Exception as e:
                    logger.warning(f"Error loading custom template {yaml_file}: {e}")

    def list_templates(self, category: Optional[str] = None) -> list[TemplateMetadata]:
        """List available templates.

        Args:
            category: Optional category filter

        Returns:
            List of template metadata
        """
        with self._cache_lock:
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
        with self._cache_lock:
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

    def _get_custom_templates_dir(self) -> Path:
        """Get the directory for custom templates."""
        custom_dir = self.templates_dir / CUSTOM_TEMPLATES_DIR
        custom_dir.mkdir(parents=True, exist_ok=True)
        return custom_dir

    def _template_to_yaml(self, template: Template) -> str:
        """Convert a Template object to YAML string."""
        data = {
            "metadata": {
                "id": template.metadata.id,
                "name": template.metadata.name,
                "description": template.metadata.description,
                "category": template.metadata.category,
                "recommended_model": template.metadata.recommended_model,
                "version": template.metadata.version,
                "author": template.metadata.author,
            },
            "parameters": [
                {
                    "name": p.name,
                    "type": p.type,
                    "required": p.required,
                    "default": p.default,
                    "description": p.description,
                    "options": p.options,
                }
                for p in template.parameters
            ],
            "system_prompt": template.system_prompt,
            "user_prompt": template.user_prompt,
        }
        if template.example_usage:
            data["example_usage"] = template.example_usage

        return yaml.dump(data, default_flow_style=False, allow_unicode=True, sort_keys=False)

    def validate_template_syntax(
        self,
        system_prompt: str,
        user_prompt: str,
        parameters: list[dict[str, Any]],
        test_values: Optional[dict[str, Any]] = None,
    ) -> Tuple[bool, list[str], list[str], Optional[dict[str, str]]]:
        """Validate template syntax and optionally render a preview.

        Args:
            system_prompt: System prompt template
            user_prompt: User prompt template
            parameters: List of parameter definitions
            test_values: Optional test values for preview

        Returns:
            Tuple of (valid, errors, warnings, rendered_preview)
        """
        errors = []
        warnings = []
        rendered_preview = None

        # Check for Jinja2 syntax errors
        try:
            self._jinja_env.from_string(system_prompt)
        except TemplateError as e:
            errors.append(f"System prompt syntax error: {e}")

        try:
            self._jinja_env.from_string(user_prompt)
        except TemplateError as e:
            errors.append(f"User prompt syntax error: {e}")

        if errors:
            return False, errors, warnings, None

        # Extract variables from templates
        system_vars = set(re.findall(r"\{\{\s*(\w+)", system_prompt))
        user_vars = set(re.findall(r"\{\{\s*(\w+)", user_prompt))
        all_template_vars = system_vars | user_vars

        # Check that all template variables have corresponding parameters
        param_names = {p.get("name") for p in parameters}
        undefined_vars = all_template_vars - param_names
        if undefined_vars:
            for var in undefined_vars:
                warnings.append(f"Variable '{var}' used in template but not defined in parameters")

        # Check for unused parameters
        unused_params = param_names - all_template_vars
        if unused_params:
            for param in unused_params:
                warnings.append(f"Parameter '{param}' defined but not used in template")

        # Validate parameter definitions
        for param in parameters:
            if not param.get("name"):
                errors.append("Parameter must have a name")
            if param.get("type") == "enum" and not param.get("options"):
                errors.append(f"Enum parameter '{param.get('name')}' must have options")

        if errors:
            return False, errors, warnings, None

        # Try to render with test values
        if test_values:
            try:
                system_template = self._jinja_env.from_string(system_prompt)
                user_template = self._jinja_env.from_string(user_prompt)
                rendered_preview = {
                    "system_prompt": system_template.render(**test_values),
                    "user_prompt": user_template.render(**test_values),
                }
            except Exception as e:
                warnings.append(f"Preview rendering failed: {e}")

        return len(errors) == 0, errors, warnings, rendered_preview

    def save_template(
        self,
        template_id: str,
        name: str,
        system_prompt: str,
        user_prompt: str,
        parameters: list[dict[str, Any]],
        description: Optional[str] = None,
        category: str = "custom",
        recommended_model: str = "claude-sonnet-4-20250514",
        version: str = "1.0",
        author: Optional[str] = None,
        example_usage: Optional[dict[str, Any]] = None,
    ) -> Template:
        """Save a new custom template.

        Args:
            template_id: Unique identifier for the template
            name: Display name
            system_prompt: System prompt template
            user_prompt: User prompt template
            parameters: List of parameter definitions
            description: Template description
            category: Template category
            recommended_model: Recommended model
            version: Template version
            author: Template author
            example_usage: Example usage

        Returns:
            Created Template object

        Raises:
            ValueError: If template already exists or validation fails
        """
        # Check if template already exists
        if self.get_template(template_id) is not None:
            raise ValueError(f"Template '{template_id}' already exists")

        # Validate template syntax
        valid, errors, _, _ = self.validate_template_syntax(
            system_prompt, user_prompt, parameters
        )
        if not valid:
            raise ValueError(f"Template validation failed: {'; '.join(errors)}")

        # Create template object
        metadata = TemplateMetadata(
            id=template_id,
            name=name,
            description=description,
            category=category,
            recommended_model=recommended_model,
            version=version,
            author=author,
        )

        template_params = [
            TemplateParameter(
                name=p.get("name"),
                type=p.get("type", "string"),
                required=p.get("required", True),
                default=p.get("default"),
                description=p.get("description"),
                options=p.get("options"),
            )
            for p in parameters
        ]

        template = Template(
            metadata=metadata,
            parameters=template_params,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            example_usage=example_usage,
        )

        # Save to file
        custom_dir = self._get_custom_templates_dir()
        template_path = custom_dir / f"{template_id}.yaml"
        yaml_content = self._template_to_yaml(template)

        with open(template_path, "w", encoding="utf-8") as f:
            f.write(yaml_content)

        # Add to cache
        with self._cache_lock:
            self._templates_cache[template_id] = template

        return template

    def update_template(
        self,
        template_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        category: Optional[str] = None,
        recommended_model: Optional[str] = None,
        version: Optional[str] = None,
        parameters: Optional[list[dict[str, Any]]] = None,
        system_prompt: Optional[str] = None,
        user_prompt: Optional[str] = None,
        example_usage: Optional[dict[str, Any]] = None,
    ) -> Template:
        """Update an existing custom template.

        Args:
            template_id: Template to update
            (other args): Optional fields to update

        Returns:
            Updated Template object

        Raises:
            ValueError: If template not found or is not a custom template
        """
        template = self.get_template(template_id)
        if template is None:
            raise ValueError(f"Template '{template_id}' not found")

        # Check if it's a custom template (only custom templates can be updated)
        custom_dir = self._get_custom_templates_dir()
        template_path = custom_dir / f"{template_id}.yaml"
        if not template_path.exists():
            raise ValueError(f"Template '{template_id}' is a built-in template and cannot be modified")

        # Update metadata
        new_metadata = TemplateMetadata(
            id=template_id,
            name=name if name is not None else template.metadata.name,
            description=description if description is not None else template.metadata.description,
            category=category if category is not None else template.metadata.category,
            recommended_model=recommended_model if recommended_model is not None else template.metadata.recommended_model,
            version=version if version is not None else template.metadata.version,
            author=template.metadata.author,
        )

        # Update parameters
        if parameters is not None:
            new_params = [
                TemplateParameter(
                    name=p.get("name"),
                    type=p.get("type", "string"),
                    required=p.get("required", True),
                    default=p.get("default"),
                    description=p.get("description"),
                    options=p.get("options"),
                )
                for p in parameters
            ]
        else:
            new_params = template.parameters

        new_system_prompt = system_prompt if system_prompt is not None else template.system_prompt
        new_user_prompt = user_prompt if user_prompt is not None else template.user_prompt
        new_example_usage = example_usage if example_usage is not None else template.example_usage

        # Validate if prompts changed
        if system_prompt is not None or user_prompt is not None or parameters is not None:
            param_dicts = [
                {"name": p.name, "type": p.type, "options": p.options}
                for p in new_params
            ]
            valid, errors, _, _ = self.validate_template_syntax(
                new_system_prompt, new_user_prompt, param_dicts
            )
            if not valid:
                raise ValueError(f"Template validation failed: {'; '.join(errors)}")

        # Create updated template
        updated_template = Template(
            metadata=new_metadata,
            parameters=new_params,
            system_prompt=new_system_prompt,
            user_prompt=new_user_prompt,
            example_usage=new_example_usage,
        )

        # Save to file
        yaml_content = self._template_to_yaml(updated_template)
        with open(template_path, "w", encoding="utf-8") as f:
            f.write(yaml_content)

        # Update cache
        with self._cache_lock:
            self._templates_cache[template_id] = updated_template

        return updated_template

    def delete_template(self, template_id: str) -> bool:
        """Delete a custom template.

        Args:
            template_id: Template to delete

        Returns:
            True if deleted successfully

        Raises:
            ValueError: If template not found or is not a custom template
        """
        template = self.get_template(template_id)
        if template is None:
            raise ValueError(f"Template '{template_id}' not found")

        # Check if it's a custom template
        custom_dir = self._get_custom_templates_dir()
        template_path = custom_dir / f"{template_id}.yaml"
        if not template_path.exists():
            raise ValueError(f"Template '{template_id}' is a built-in template and cannot be deleted")

        # Delete file
        template_path.unlink()

        # Remove from cache
        with self._cache_lock:
            if template_id in self._templates_cache:
                del self._templates_cache[template_id]

        return True

    def is_custom_template(self, template_id: str) -> bool:
        """Check if a template is a custom (user-created) template."""
        custom_dir = self._get_custom_templates_dir()
        return (custom_dir / f"{template_id}.yaml").exists()


# Singleton instance
_engine: Optional[TemplateEngine] = None


def get_template_engine() -> TemplateEngine:
    """Get or create the template engine singleton."""
    global _engine
    if _engine is None:
        _engine = TemplateEngine()
    return _engine
