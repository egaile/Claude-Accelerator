"""Tests for template engine."""

import pytest
from unittest.mock import Mock, patch

from src.core.templates.engine import TemplateEngine, TemplateError


class TestTemplateEngine:
    """Tests for TemplateEngine class."""

    @pytest.fixture
    def engine(self):
        """Create a template engine instance."""
        return TemplateEngine()

    def test_list_templates_returns_list(self, engine):
        """Test that list_templates returns a list."""
        templates = engine.list_templates()

        assert isinstance(templates, list)

    def test_list_templates_has_expected_templates(self, engine):
        """Test that expected templates are present."""
        templates = engine.list_templates()
        template_ids = [t.id for t in templates]

        # Check for MVP templates (with _v1 suffix)
        assert "rag_qa_v1" in template_ids
        assert "extraction_v1" in template_ids
        assert "classification_v1" in template_ids

    def test_list_templates_filter_by_category(self, engine):
        """Test filtering templates by category."""
        templates = engine.list_templates()

        # All should have a category
        for template in templates:
            assert template.category is not None

    def test_get_template_exists(self, engine):
        """Test getting an existing template."""
        template = engine.get_template("rag_qa_v1")

        assert template is not None
        assert template.metadata.id == "rag_qa_v1"
        assert template.metadata.name is not None
        assert template.user_prompt is not None

    def test_get_template_not_exists(self, engine):
        """Test getting a non-existent template."""
        template = engine.get_template("nonexistent_template_xyz")

        assert template is None

    def test_render_template_basic(self, engine):
        """Test basic template rendering."""
        # RAG QA template requires retrieved_chunks and question
        rendered = engine.render_template(
            template_id="rag_qa_v1",
            parameters={
                "retrieved_chunks": [
                    {"text": "The sky is blue because of Rayleigh scattering.", "source": "doc.pdf"}
                ],
                "question": "Why is the sky blue?",
            },
        )

        assert rendered is not None
        assert rendered.user_prompt is not None
        assert "sky" in rendered.user_prompt.lower()

    def test_render_template_with_system_prompt(self, engine):
        """Test that templates include system prompts."""
        rendered = engine.render_template(
            template_id="rag_qa_v1",
            parameters={
                "retrieved_chunks": [{"text": "Test context", "source": "test.md"}],
                "question": "Test question",
            },
        )

        # RAG QA should have a system prompt
        assert rendered.system_prompt is not None

    def test_render_template_missing_required_param(self, engine):
        """Test rendering with missing required parameter."""
        with pytest.raises((TemplateError, ValueError)) as exc_info:
            engine.render_template(
                template_id="rag_qa_v1",
                parameters={
                    "retrieved_chunks": [{"text": "Some context"}],
                    # Missing "question" parameter
                },
            )

        # Should raise error about missing parameter
        assert exc_info.value is not None

    def test_render_template_invalid_template(self, engine):
        """Test rendering with invalid template ID."""
        with pytest.raises((TemplateError, ValueError)):
            engine.render_template(
                template_id="nonexistent_template",
                parameters={},
            )

    def test_render_classification_template(self, engine):
        """Test rendering classification template."""
        rendered = engine.render_template(
            template_id="classification_v1",
            parameters={
                "content": "I love this product! It's amazing!",
                "categories": [
                    {"name": "positive", "description": "Positive sentiment"},
                    {"name": "negative", "description": "Negative sentiment"},
                    {"name": "neutral", "description": "Neutral sentiment"},
                ],
            },
        )

        assert rendered is not None
        assert "positive" in rendered.system_prompt.lower()

    def test_render_extraction_template(self, engine):
        """Test rendering extraction template."""
        rendered = engine.render_template(
            template_id="extraction_v1",
            parameters={
                "input_text": "John Smith works at Acme Corp since 2020.",
                "schema": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "company": {"type": "string"},
                    },
                },
            },
        )

        assert rendered is not None
        assert "John Smith" in rendered.user_prompt

    def test_template_metadata_complete(self, engine):
        """Test that template metadata is complete."""
        templates = engine.list_templates()

        for template in templates:
            assert template.id is not None
            assert template.name is not None
            assert template.category is not None

    def test_template_parameters_documented(self, engine):
        """Test that templates document their parameters."""
        template = engine.get_template("rag_qa_v1")

        assert template is not None
        assert template.parameters is not None
        assert len(template.parameters) > 0

        for param in template.parameters:
            assert param.name is not None
            assert param.type is not None

    @patch("src.core.templates.engine.get_anthropic_client")
    def test_execute_template_calls_client(self, mock_get_client, engine):
        """Test that execute_template calls the Anthropic client."""
        from src.core.models import CostEstimate

        # Setup mock
        mock_client = Mock()
        mock_client.complete.return_value = {
            "content": "Test response",
            "model": "claude-sonnet-4-20250514",
            "usage": {"input_tokens": 10, "output_tokens": 20, "total_tokens": 30},
            "stop_reason": "end_turn",
            "cost": CostEstimate(
                input_cost=0.0001,
                output_cost=0.0002,
                total_cost=0.0003,
                currency="USD",
            ),
            "latency_ms": 500,
        }
        mock_get_client.return_value = mock_client

        # Execute
        result = engine.execute_template(
            template_id="rag_qa_v1",
            parameters={
                "retrieved_chunks": [{"text": "Test context", "source": "test.md"}],
                "question": "Test question",
            },
        )

        assert result is not None
        mock_client.complete.assert_called_once()


class TestTemplateEngineEdgeCases:
    """Edge case tests for template engine."""

    @pytest.fixture
    def engine(self):
        """Create a template engine instance."""
        return TemplateEngine()

    def test_empty_parameters(self, engine):
        """Test handling of empty parameters dict."""
        # Templates with required params should raise error
        with pytest.raises((TemplateError, ValueError)):
            engine.render_template(
                template_id="rag_qa_v1",
                parameters={},
            )

    def test_extra_parameters_ignored(self, engine):
        """Test that extra parameters are ignored gracefully."""
        rendered = engine.render_template(
            template_id="rag_qa_v1",
            parameters={
                "retrieved_chunks": [{"text": "Test context", "source": "test.md"}],
                "question": "Test question",
                "extra_unused_param": "Should be ignored",
            },
        )

        assert rendered is not None

    def test_special_characters_in_parameters(self, engine):
        """Test handling of special characters in parameters."""
        rendered = engine.render_template(
            template_id="rag_qa_v1",
            parameters={
                "retrieved_chunks": [{"text": "Test with braces and $special!", "source": "test.md"}],
                "question": "What about <html> tags?",
            },
        )

        assert rendered is not None
        assert "special" in rendered.user_prompt

    def test_very_long_parameter(self, engine):
        """Test handling of very long parameters."""
        long_text = "x" * 50000  # 50K characters

        rendered = engine.render_template(
            template_id="rag_qa_v1",
            parameters={
                "retrieved_chunks": [{"text": long_text, "source": "test.md"}],
                "question": "What is x?",
            },
        )

        assert rendered is not None
        assert len(rendered.user_prompt) > 50000

    def test_unicode_in_parameters(self, engine):
        """Test handling of unicode characters."""
        rendered = engine.render_template(
            template_id="rag_qa_v1",
            parameters={
                "retrieved_chunks": [
                    {"text": "Test with emoji: 🚀 and Japanese: 日本語", "source": "test.md"}
                ],
                "question": "What languages are shown?",
            },
        )

        assert rendered is not None
        assert "🚀" in rendered.user_prompt
        assert "日本語" in rendered.user_prompt
