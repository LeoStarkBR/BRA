"""Tests for companies endpoints."""
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_companies_list_and_get():
    resp = client.get("/api/v1/companies")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data and "total" in data

    # get non-existing company
    resp = client.get("/api/v1/companies/1")
    assert resp.status_code in (200, 404)
