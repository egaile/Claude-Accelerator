"""Tests for health endpoints."""


def test_health_check(client):
    """Test health endpoint returns healthy status."""
    response = client.get("/v1/health")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "healthy"
    assert data["version"] == "0.1.0"
    assert "checks" in data


def test_liveness_check(client):
    """Test liveness endpoint returns ok."""
    response = client.get("/v1/live")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_check(client):
    """Test readiness endpoint."""
    response = client.get("/v1/ready")
    assert response.status_code == 200

    data = response.json()
    assert "ready" in data
    assert "checks" in data
