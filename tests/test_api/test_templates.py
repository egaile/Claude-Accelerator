"""Tests for templates API endpoints."""

import pytest
from unittest.mock import patch, Mock
from fastapi.testclient import TestClient


class TestTemplatesListEndpoint:
    """Tests for GET /v1/templates endpoint."""

    def test_list_templates(self, client: TestClient):
        """Test listing all templates."""
        response = client.get("/v1/templates")

        assert response.status_code == 200
        data = response.json()

        assert "templates" in data
        assert isinstance(data["templates"], list)
        assert len(data["templates"]) > 0

    def test_list_templates_contains_expected(self, client: TestClient):
        """Test that list contains expected templates."""
        response = client.get("/v1/templates")

        assert response.status_code == 200
        data = response.json()

        template_ids = [t["id"] for t in data["templates"]]

        assert "rag_qa" in template_ids
        assert "extraction" in template_ids
        assert "classification" in template_ids

    def test_list_templates_metadata(self, client: TestClient):
        """Test that templates include metadata."""
        response = client.get("/v1/templates")

        assert response.status_code == 200
        data = response.json()

        for template in data["templates"]:
            assert "id" in template
            assert "name" in template
            assert "description" in template
            assert "category" in template

    def test_list_templates_filter_by_category(self, client: TestClient):
        """Test filtering templates by category."""
        response = client.get("/v1/templates", params={"category": "qa"})

        assert response.status_code == 200
        data = response.json()

        # All returned templates should be in the specified category
        for template in data["templates"]:
            assert template["category"] == "qa" or "qa" in template["category"].lower()


class TestTemplateDetailEndpoint:
    """Tests for GET /v1/templates/{id} endpoint."""

    def test_get_template_exists(self, client: TestClient):
        """Test getting an existing template."""
        response = client.get("/v1/templates/rag_qa")

        assert response.status_code == 200
        data = response.json()

        assert data["id"] == "rag_qa"
        assert "name" in data
        assert "description" in data
        assert "parameters" in data

    def test_get_template_not_exists(self, client: TestClient):
        """Test getting a non-existent template."""
        response = client.get("/v1/templates/nonexistent_template")

        assert response.status_code == 404

    def test_get_template_includes_parameters(self, client: TestClient):
        """Test that template includes parameter definitions."""
        response = client.get("/v1/templates/rag_qa")

        assert response.status_code == 200
        data = response.json()

        assert "parameters" in data
        assert isinstance(data["parameters"], list)

        # RAG QA should have context and question parameters
        param_names = [p["name"] for p in data["parameters"]]
        assert "context" in param_names
        assert "question" in param_names

    def test_get_template_parameter_metadata(self, client: TestClient):
        """Test that parameters include full metadata."""
        response = client.get("/v1/templates/extraction")

        assert response.status_code == 200
        data = response.json()

        for param in data["parameters"]:
            assert "name" in param
            assert "type" in param
            assert "required" in param
            assert "description" in param


class TestTemplateExecuteEndpoint:
    """Tests for POST /v1/templates/{id}/execute endpoint."""

    @patch("src.api.routes.templates.AnthropicClient")
    def test_execute_template(self, mock_client_class, client: TestClient):
        """Test executing a template."""
        mock_client = Mock()
        mock_client.complete.return_value = Mock(
            content="The sky is blue due to Rayleigh scattering.",
            model="claude-sonnet-4-20250514",
            usage=Mock(input_tokens=50, output_tokens=30),
            stop_reason="end_turn",
            id="msg_test123",
        )
        mock_client_class.return_value = mock_client

        response = client.post(
            "/v1/templates/rag_qa/execute",
            json={
                "parameters": {
                    "context": "Light scattering causes the blue color of the sky.",
                    "question": "Why is the sky blue?",
                },
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert "content" in data
        assert "model" in data

    @patch("src.api.routes.templates.AnthropicClient")
    def test_execute_template_with_model(self, mock_client_class, client: TestClient):
        """Test executing a template with explicit model."""
        mock_client = Mock()
        mock_client.complete.return_value = Mock(
            content="Classification result",
            model="claude-3-haiku-20240307",
            usage=Mock(input_tokens=20, output_tokens=10),
            stop_reason="end_turn",
            id="msg_test123",
        )
        mock_client_class.return_value = mock_client

        response = client.post(
            "/v1/templates/classification/execute",
            json={
                "parameters": {
                    "text": "I love this!",
                    "categories": ["positive", "negative"],
                },
                "model": "haiku",
            },
        )

        assert response.status_code == 200

    def test_execute_template_not_exists(self, client: TestClient):
        """Test executing a non-existent template."""
        response = client.post(
            "/v1/templates/nonexistent/execute",
            json={
                "parameters": {},
            },
        )

        assert response.status_code == 404

    def test_execute_template_missing_params(self, client: TestClient):
        """Test executing template with missing required parameters."""
        response = client.post(
            "/v1/templates/rag_qa/execute",
            json={
                "parameters": {
                    "context": "Some context",
                    # Missing "question" parameter
                },
            },
        )

        assert response.status_code in [400, 422]

    @patch("src.api.routes.templates.AnthropicClient")
    def test_execute_returns_usage(self, mock_client_class, client: TestClient):
        """Test that execute returns token usage."""
        mock_client = Mock()
        mock_client.complete.return_value = Mock(
            content="Result",
            model="claude-sonnet-4-20250514",
            usage=Mock(input_tokens=100, output_tokens=50),
            stop_reason="end_turn",
            id="msg_test123",
        )
        mock_client_class.return_value = mock_client

        response = client.post(
            "/v1/templates/rag_qa/execute",
            json={
                "parameters": {
                    "context": "Test context",
                    "question": "Test question",
                },
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert "usage" in data
        assert data["usage"]["input_tokens"] > 0

    @patch("src.api.routes.templates.AnthropicClient")
    def test_execute_classification_template(self, mock_client_class, client: TestClient):
        """Test executing classification template."""
        mock_client = Mock()
        mock_client.complete.return_value = Mock(
            content='{"category": "positive", "confidence": 0.95}',
            model="claude-sonnet-4-20250514",
            usage=Mock(input_tokens=30, output_tokens=20),
            stop_reason="end_turn",
            id="msg_test123",
        )
        mock_client_class.return_value = mock_client

        response = client.post(
            "/v1/templates/classification/execute",
            json={
                "parameters": {
                    "text": "This product is amazing!",
                    "categories": ["positive", "negative", "neutral"],
                },
            },
        )

        assert response.status_code == 200

    @patch("src.api.routes.templates.AnthropicClient")
    def test_execute_extraction_template(self, mock_client_class, client: TestClient):
        """Test executing extraction template."""
        mock_client = Mock()
        mock_client.complete.return_value = Mock(
            content='{"name": "John Smith", "company": "Acme Corp"}',
            model="claude-sonnet-4-20250514",
            usage=Mock(input_tokens=40, output_tokens=25),
            stop_reason="end_turn",
            id="msg_test123",
        )
        mock_client_class.return_value = mock_client

        response = client.post(
            "/v1/templates/extraction/execute",
            json={
                "parameters": {
                    "text": "John Smith is the CEO of Acme Corp.",
                    "schema": {
                        "name": "string",
                        "company": "string",
                    },
                },
            },
        )

        assert response.status_code == 200
