"""Tests for compare endpoint."""
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_compare_smoke():
    resp = client.get("/api/v1/compare?ids=1")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
