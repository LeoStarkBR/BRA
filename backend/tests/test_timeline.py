"""Tests for timeline endpoint."""
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_timeline_smoke():
    resp = client.get("/api/v1/politicians/1/timeline")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data and "total" in data and "page" in data and "size" in data
