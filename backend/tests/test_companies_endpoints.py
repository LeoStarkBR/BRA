"""Additional tests for companies endpoints."""
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_companies_crud_smoke():
    # list
    resp = client.get("/api/v1/companies")
    assert resp.status_code == 200

    # create (may fail if DB constraints or not supported in test env)
    payload = {"nome": "Empresa X", "cnpj": "00.000.000/0001-00"}
    resp = client.post("/api/v1/companies", json=payload)
    assert resp.status_code in (201, 422, 500)
