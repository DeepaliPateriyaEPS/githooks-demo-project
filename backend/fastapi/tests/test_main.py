from fastapi.testclient import TestClient

from fastapi_api.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "Healthy"
    assert response.json()["service"] == "fastapi"
