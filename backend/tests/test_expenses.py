"""Tests for expenses endpoints."""
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_expenses_list_and_politician_expenses():
    resp = client.get("/api/v1/expenses")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data and "total" in data and "page" in data and "size" in data

    resp = client.get("/api/v1/politicians/1/expenses")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data and "total" in data and "page" in data and "size" in data
