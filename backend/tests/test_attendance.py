"""Tests for attendance endpoints."""
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_attendance_list_and_politician_attendance():
    resp = client.get("/api/v1/attendance")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data and "total" in data and "page" in data and "size" in data

    resp = client.get("/api/v1/politicians/1/attendance")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data and "total" in data and "page" in data and "size" in data
