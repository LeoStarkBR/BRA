"""Tests for politician child resources: expenses, attendance, votes, bills."""
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_politician_children_list_endpoints():
    base = "/api/v1/politicians/1"
    for path in ["/expenses", "/attendance", "/votes", "/bills"]:
        resp = client.get(base + path)
        assert resp.status_code == 200
        data = resp.json()
        assert "items" in data and "total" in data and "page" in data and "size" in data
