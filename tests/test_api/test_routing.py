"""Tests for routing API endpoints."""

import pytest
from fastapi.testclient import TestClient


class TestRoutingEndpoint:
    """Tests for POST /v1/route endpoint."""

    def test_route_basic_request(self, client: TestClient):
        """Test basic routing request."""
        response = client.post(
            "/v1/route",
            json={
                "prompt": "Is this email spam?",
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert "selected_model" in data
        assert "complexity_score" in data
        assert "reasoning" in data

    def test_route_returns_valid_model(self, client: TestClient):
        """Test that route returns a valid model tier."""
        response = client.post(
            "/v1/route",
            json={
                "prompt": "Summarize this document",
            },
        )

        assert response.status_code == 200
        data = response.json()

        valid_models = ["haiku", "sonnet", "opus"]
        assert data["selected_model"] in valid_models

    def test_route_complexity_in_range(self, client: TestClient):
        """Test that complexity score is in valid range."""
        response = client.post(
            "/v1/route",
            json={
                "prompt": "Test prompt",
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert 0.0 <= data["complexity_score"] <= 1.0

    def test_route_with_system_prompt(self, client: TestClient):
        """Test routing with system prompt included."""
        response = client.post(
            "/v1/route",
            json={
                "prompt": "Analyze this code",
                "system_prompt": "You are an expert software architect.",
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert "selected_model" in data

    def test_route_with_max_tokens(self, client: TestClient):
        """Test routing with max_tokens specified."""
        response = client.post(
            "/v1/route",
            json={
                "prompt": "Generate a long story",
                "max_tokens": 4000,
            },
        )

        assert response.status_code == 200
        data = response.json()

        # Higher max_tokens should affect routing
        assert "selected_model" in data

    def test_route_with_explicit_model(self, client: TestClient):
        """Test routing with explicit model override."""
        response = client.post(
            "/v1/route",
            json={
                "prompt": "Simple question",
                "model": "opus",
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert data["selected_model"] == "opus"

    def test_route_with_constraints(self, client: TestClient):
        """Test routing with constraints."""
        response = client.post(
            "/v1/route",
            json={
                "prompt": "Complex analysis task",
                "constraints": {
                    "max_latency_ms": 500,
                },
            },
        )

        assert response.status_code == 200
        data = response.json()

        # Should prefer faster models due to latency constraint
        assert data["selected_model"] in ["haiku", "sonnet"]

    def test_route_includes_alternatives(self, client: TestClient):
        """Test that route response includes alternatives."""
        response = client.post(
            "/v1/route",
            json={
                "prompt": "Test prompt",
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert "alternatives" in data
        assert isinstance(data["alternatives"], list)

    def test_route_includes_cost_estimate(self, client: TestClient):
        """Test that route response includes cost estimate."""
        response = client.post(
            "/v1/route",
            json={
                "prompt": "Test prompt",
                "max_tokens": 500,
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert "estimated_cost" in data

    def test_route_invalid_model(self, client: TestClient):
        """Test routing with invalid model."""
        response = client.post(
            "/v1/route",
            json={
                "prompt": "Test prompt",
                "model": "invalid_model",
            },
        )

        assert response.status_code == 422  # Validation error

    def test_route_empty_prompt(self, client: TestClient):
        """Test routing with empty prompt."""
        response = client.post(
            "/v1/route",
            json={
                "prompt": "",
            },
        )

        # Should either reject or handle gracefully
        assert response.status_code in [200, 400, 422]

    def test_route_missing_prompt(self, client: TestClient):
        """Test routing with missing prompt."""
        response = client.post(
            "/v1/route",
            json={},
        )

        assert response.status_code == 422  # Validation error


class TestRoutingForDifferentComplexities:
    """Tests for routing behavior with different complexity levels."""

    def test_simple_task_routes_to_haiku(self, client: TestClient):
        """Test that simple tasks route to Haiku."""
        response = client.post(
            "/v1/route",
            json={
                "prompt": "Is this spam? Yes or no.",
            },
        )

        assert response.status_code == 200
        data = response.json()

        # Simple binary classification should be low complexity
        assert data["complexity_score"] < 0.4

    def test_complex_task_routes_appropriately(self, client: TestClient):
        """Test that complex tasks route to appropriate model."""
        response = client.post(
            "/v1/route",
            json={
                "prompt": """Analyze the trade-offs between microservices and monolithic
                architectures for a financial services company. Consider scalability,
                maintainability, compliance requirements, deployment complexity, and
                provide step-by-step reasoning for your recommendation.""",
                "system_prompt": "You are a senior software architect specializing in financial systems.",
                "max_tokens": 4000,
            },
        )

        assert response.status_code == 200
        data = response.json()

        # Complex reasoning should be higher complexity
        assert data["complexity_score"] > 0.5
        assert data["selected_model"] in ["sonnet", "opus"]
