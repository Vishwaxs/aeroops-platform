"""Integration tests for operational endpoints."""

from __future__ import annotations


def test_root_returns_metadata(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["docs"] == "/docs"


def test_health_reports_database_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"
    assert body["cache"] == "disabled"  # no REDIS_URL in tests


def test_metrics_endpoint_exposes_prometheus(client):
    # generate at least one request first
    client.get("/")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "aeroops_http_requests_total" in response.text
