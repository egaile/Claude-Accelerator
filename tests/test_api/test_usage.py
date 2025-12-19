"""Tests for usage API endpoints."""

import pytest
from fastapi.testclient import TestClient


class TestUsageSummaryEndpoint:
    """Tests for GET /v1/usage/summary endpoint."""

    def test_get_usage_summary(self, client: TestClient):
        """Test getting usage summary."""
        response = client.get("/v1/usage/summary")

        assert response.status_code == 200
        data = response.json()

        # Should have summary fields
        assert "total_requests" in data or "request_count" in data
        assert "total_tokens" in data or "token_count" in data

    def test_usage_summary_with_date_range(self, client: TestClient):
        """Test usage summary with date range filter."""
        response = client.get(
            "/v1/usage/summary",
            params={
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
            },
        )

        assert response.status_code == 200

    def test_usage_summary_by_model(self, client: TestClient):
        """Test usage summary grouped by model."""
        response = client.get(
            "/v1/usage/summary",
            params={"group_by": "model"},
        )

        assert response.status_code == 200


class TestUsageCostsEndpoint:
    """Tests for GET /v1/usage/costs endpoint."""

    def test_get_usage_costs(self, client: TestClient):
        """Test getting usage costs."""
        response = client.get("/v1/usage/costs")

        assert response.status_code == 200
        data = response.json()

        assert "total_cost" in data
        assert "currency" in data

    def test_usage_costs_with_date_range(self, client: TestClient):
        """Test usage costs with date range filter."""
        response = client.get(
            "/v1/usage/costs",
            params={
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
            },
        )

        assert response.status_code == 200

    def test_usage_costs_by_model(self, client: TestClient):
        """Test usage costs grouped by model."""
        response = client.get(
            "/v1/usage/costs",
            params={"group_by": "model"},
        )

        assert response.status_code == 200
        data = response.json()

        # Should have breakdown by model
        assert "by_model" in data or "breakdown" in data or "costs" in data


class TestUsageRecordsEndpoint:
    """Tests for GET /v1/usage/records endpoint."""

    def test_list_usage_records(self, client: TestClient):
        """Test listing usage records."""
        response = client.get("/v1/usage/records")

        assert response.status_code == 200
        data = response.json()

        assert "records" in data
        assert isinstance(data["records"], list)

    def test_usage_records_pagination(self, client: TestClient):
        """Test usage records with pagination."""
        response = client.get(
            "/v1/usage/records",
            params={
                "limit": 10,
                "offset": 0,
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert len(data["records"]) <= 10

    def test_usage_records_filter_by_model(self, client: TestClient):
        """Test filtering usage records by model."""
        response = client.get(
            "/v1/usage/records",
            params={"model": "sonnet"},
        )

        assert response.status_code == 200
