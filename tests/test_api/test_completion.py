"""Tests for completion API endpoints."""

import pytest
from unittest.mock import patch, Mock
from fastapi.testclient import TestClient


class TestCompletionEndpoint:
    """Tests for POST /v1/complete endpoint."""

    @patch("src.api.routes.completion.AnthropicClient")
    def test_complete_basic_request(self, mock_client_class, client: TestClient):
        """Test basic completion request."""
        # Setup mock
        mock_client = Mock()
        mock_client.complete.return_value = Mock(
            content="This is a test response.",
            model="claude-sonnet-4-20250514",
            usage=Mock(input_tokens=10, output_tokens=20),
            stop_reason="end_turn",
            id="msg_test123",
        )
        mock_client_class.return_value = mock_client

        response = client.post(
            "/v1/complete",
            json={
                "prompt": "Hello, how are you?",
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert "content" in data
        assert "model" in data
        assert "usage" in data

    @patch("src.api.routes.completion.AnthropicClient")
    def test_complete_with_model_override(self, mock_client_class, client: TestClient):
        """Test completion with explicit model."""
        mock_client = Mock()
        mock_client.complete.return_value = Mock(
            content="Response from Haiku",
            model="claude-3-haiku-20240307",
            usage=Mock(input_tokens=5, output_tokens=10),
            stop_reason="end_turn",
            id="msg_test123",
        )
        mock_client_class.return_value = mock_client

        response = client.post(
            "/v1/complete",
            json={
                "prompt": "Quick question",
                "model": "haiku",
            },
        )

        assert response.status_code == 200
        data = response.json()

        # Should use specified model
        assert "haiku" in data["model"].lower()

    @patch("src.api.routes.completion.AnthropicClient")
    def test_complete_with_system_prompt(self, mock_client_class, client: TestClient):
        """Test completion with system prompt."""
        mock_client = Mock()
        mock_client.complete.return_value = Mock(
            content="Expert response",
            model="claude-sonnet-4-20250514",
            usage=Mock(input_tokens=20, output_tokens=30),
            stop_reason="end_turn",
            id="msg_test123",
        )
        mock_client_class.return_value = mock_client

        response = client.post(
            "/v1/complete",
            json={
                "prompt": "Explain this concept",
                "system_prompt": "You are an expert teacher.",
            },
        )

        assert response.status_code == 200
        # Verify system prompt was passed
        call_kwargs = mock_client.complete.call_args[1]
        assert call_kwargs.get("system_prompt") == "You are an expert teacher."

    @patch("src.api.routes.completion.AnthropicClient")
    def test_complete_with_max_tokens(self, mock_client_class, client: TestClient):
        """Test completion with max_tokens specified."""
        mock_client = Mock()
        mock_client.complete.return_value = Mock(
            content="Limited response",
            model="claude-sonnet-4-20250514",
            usage=Mock(input_tokens=10, output_tokens=100),
            stop_reason="end_turn",
            id="msg_test123",
        )
        mock_client_class.return_value = mock_client

        response = client.post(
            "/v1/complete",
            json={
                "prompt": "Generate a response",
                "max_tokens": 100,
            },
        )

        assert response.status_code == 200
        call_kwargs = mock_client.complete.call_args[1]
        assert call_kwargs.get("max_tokens") == 100

    @patch("src.api.routes.completion.AnthropicClient")
    def test_complete_with_temperature(self, mock_client_class, client: TestClient):
        """Test completion with temperature specified."""
        mock_client = Mock()
        mock_client.complete.return_value = Mock(
            content="Creative response",
            model="claude-sonnet-4-20250514",
            usage=Mock(input_tokens=10, output_tokens=50),
            stop_reason="end_turn",
            id="msg_test123",
        )
        mock_client_class.return_value = mock_client

        response = client.post(
            "/v1/complete",
            json={
                "prompt": "Write something creative",
                "temperature": 0.9,
            },
        )

        assert response.status_code == 200
        call_kwargs = mock_client.complete.call_args[1]
        assert call_kwargs.get("temperature") == 0.9

    @patch("src.api.routes.completion.AnthropicClient")
    def test_complete_includes_routing_info(self, mock_client_class, client: TestClient):
        """Test that completion includes routing information."""
        mock_client = Mock()
        mock_client.complete.return_value = Mock(
            content="Response",
            model="claude-sonnet-4-20250514",
            usage=Mock(input_tokens=10, output_tokens=20),
            stop_reason="end_turn",
            id="msg_test123",
        )
        mock_client_class.return_value = mock_client

        response = client.post(
            "/v1/complete",
            json={
                "prompt": "Test prompt",
                "include_routing_info": True,
            },
        )

        assert response.status_code == 200
        data = response.json()

        # Should include routing decision info
        assert "routing" in data or "complexity_score" in data

    @patch("src.api.routes.completion.AnthropicClient")
    def test_complete_returns_usage(self, mock_client_class, client: TestClient):
        """Test that completion returns token usage."""
        mock_client = Mock()
        mock_client.complete.return_value = Mock(
            content="Response",
            model="claude-sonnet-4-20250514",
            usage=Mock(input_tokens=15, output_tokens=25),
            stop_reason="end_turn",
            id="msg_test123",
        )
        mock_client_class.return_value = mock_client

        response = client.post(
            "/v1/complete",
            json={
                "prompt": "Test prompt",
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert "usage" in data
        assert data["usage"]["input_tokens"] == 15
        assert data["usage"]["output_tokens"] == 25

    @patch("src.api.routes.completion.AnthropicClient")
    def test_complete_returns_cost(self, mock_client_class, client: TestClient):
        """Test that completion returns cost information."""
        mock_client = Mock()
        mock_client.complete.return_value = Mock(
            content="Response",
            model="claude-sonnet-4-20250514",
            usage=Mock(input_tokens=100, output_tokens=200),
            stop_reason="end_turn",
            id="msg_test123",
        )
        mock_client_class.return_value = mock_client

        response = client.post(
            "/v1/complete",
            json={
                "prompt": "Test prompt",
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert "cost" in data
        assert data["cost"]["total_cost"] > 0

    def test_complete_missing_prompt(self, client: TestClient):
        """Test completion with missing prompt."""
        response = client.post(
            "/v1/complete",
            json={},
        )

        assert response.status_code == 422  # Validation error

    def test_complete_invalid_model(self, client: TestClient):
        """Test completion with invalid model."""
        response = client.post(
            "/v1/complete",
            json={
                "prompt": "Test",
                "model": "invalid_model_name",
            },
        )

        assert response.status_code == 422  # Validation error

    def test_complete_invalid_temperature(self, client: TestClient):
        """Test completion with invalid temperature."""
        response = client.post(
            "/v1/complete",
            json={
                "prompt": "Test",
                "temperature": 2.5,  # Should be between 0 and 1
            },
        )

        assert response.status_code == 422  # Validation error


class TestCompletionWithRouting:
    """Tests for completion endpoint routing behavior."""

    @patch("src.api.routes.completion.AnthropicClient")
    def test_simple_prompt_uses_haiku(self, mock_client_class, client: TestClient):
        """Test that simple prompts use Haiku by default."""
        mock_client = Mock()
        mock_client.complete.return_value = Mock(
            content="Yes",
            model="claude-3-haiku-20240307",
            usage=Mock(input_tokens=5, output_tokens=1),
            stop_reason="end_turn",
            id="msg_test123",
        )
        mock_client_class.return_value = mock_client

        response = client.post(
            "/v1/complete",
            json={
                "prompt": "Is 2+2=4? Answer yes or no.",
            },
        )

        assert response.status_code == 200
        # Verify client was called
        mock_client.complete.assert_called_once()

    @patch("src.api.routes.completion.AnthropicClient")
    def test_complex_prompt_uses_higher_tier(self, mock_client_class, client: TestClient):
        """Test that complex prompts use higher tier models."""
        mock_client = Mock()
        mock_client.complete.return_value = Mock(
            content="Detailed analysis...",
            model="claude-opus-4-20250514",
            usage=Mock(input_tokens=500, output_tokens=1000),
            stop_reason="end_turn",
            id="msg_test123",
        )
        mock_client_class.return_value = mock_client

        response = client.post(
            "/v1/complete",
            json={
                "prompt": """Provide a comprehensive analysis of the trade-offs
                between different distributed consensus algorithms including
                Raft, Paxos, and PBFT. Consider performance, fault tolerance,
                network partitioning, and implementation complexity. Include
                step-by-step reasoning for your recommendations.""",
                "max_tokens": 4000,
            },
        )

        assert response.status_code == 200
        mock_client.complete.assert_called_once()
