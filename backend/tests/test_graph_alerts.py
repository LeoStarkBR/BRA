"""Tests for the graph and alerts endpoints."""
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_graph_endpoint():
    resp = client.get("/api/v1/graph")
    assert resp.status_code == 200
    data = resp.json()
    assert "nodes" in data
    assert "edges" in data
    assert isinstance(data["nodes"], list)
    assert isinstance(data["edges"], list)


def test_alerts_endpoint():
    resp = client.get("/api/v1/alerts")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data
    assert isinstance(data["items"], list)
    assert isinstance(data["total"], int)


def test_alerts_trigger():
    resp = client.post("/api/v1/alerts/trigger")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "success"
    assert "created" in data
    assert isinstance(data["created"], int)
