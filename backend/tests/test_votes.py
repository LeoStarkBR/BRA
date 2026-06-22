"""Tests for votes endpoints."""
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_votes_list_and_politician_votes():
    resp = client.get("/api/v1/votes")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data and "total" in data and "page" in data and "size" in data

    resp = client.get("/api/v1/politicians/1/votes")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data and "total" in data and "page" in data and "size" in data
