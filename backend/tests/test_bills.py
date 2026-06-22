"""Tests for bills endpoints."""
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_bills_list_and_politician_bills():
    resp = client.get("/api/v1/bills")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data and "total" in data and "page" in data and "size" in data

    resp = client.get("/api/v1/politicians/1/bills")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data and "total" in data and "page" in data and "size" in data
