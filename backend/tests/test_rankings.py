"""Tests for rankings endpoint."""
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_rankings_endpoint():
    resp = client.get("/api/v1/rankings")
    assert resp.status_code == 200
    data = resp.json()
    assert "maiores_gastos" in data and "mais_presentes" in data and "mais_projetos" in data and "maior_patrimonio" in data
    for key in ["maiores_gastos", "mais_presentes", "mais_projetos", "maior_patrimonio"]:
        assert isinstance(data[key], list)
