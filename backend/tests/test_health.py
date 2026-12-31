
from app.core.config import settings


def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == f"Welcome to {settings.APP_NAME}"


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["service"] == "fittrack-backend"
    assert data["version"] == settings.APP_VERSION
    assert data["environment"] == settings.APP_ENV


def test_invalid_endpoint(client):
    response = client.get("/invalid-endpoint")

    assert response.status_code == 404


def test_openapi_schema(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == settings.APP_NAME
