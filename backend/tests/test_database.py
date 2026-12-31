
import pytest

from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.db.session import engine


@pytest.fixture(autouse=True)
def require_test_database():
    if (
        settings.APP_ENV != "testing"
        or make_url(settings.DATABASE_URL).database != "fittrack_test_db"
    ):
        pytest.skip("Dedicated testing database required")


def test_database_health(client):
    response = client.get("/health/db")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["database"] == "connected"


def test_database_unavailable(client, monkeypatch):

    def failed_connection():
        raise SQLAlchemyError("Simulated database failure")

    monkeypatch.setattr(engine, "connect", failed_connection)

    response = client.get("/health/db")

    assert response.status_code == 503
    assert response.json()["status"] == "unhealthy"
    assert response.json()["database"] == "disconnected"
