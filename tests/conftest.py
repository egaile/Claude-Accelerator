"""Pytest configuration and fixtures."""

import os
from typing import Generator

import pytest
from fastapi.testclient import TestClient

# Set test environment before importing app
os.environ["APP_ENV"] = "development"
os.environ["ANTHROPIC_API_KEY"] = "sk-ant-test-key-for-testing"
os.environ["DATABASE_URL"] = "sqlite:///./test_accelerator.db"


@pytest.fixture(scope="session")
def app():
    """Create test application."""
    from src.main import create_app

    return create_app()


@pytest.fixture(scope="session")
def client(app) -> Generator[TestClient, None, None]:
    """Create test client."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def mock_anthropic_response():
    """Mock Anthropic API response."""
    return {
        "content": "This is a test response.",
        "model": "claude-sonnet-4-20250514",
        "usage": {"input_tokens": 10, "output_tokens": 20},
        "stop_reason": "end_turn",
        "id": "msg_test123",
    }
