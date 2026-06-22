"""Tests for search endpoint."""
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_search_smoke():
    resp = client.get("/api/v1/search?q=test")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
