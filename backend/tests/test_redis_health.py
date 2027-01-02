from unittest.mock import Mock

from fastapi.testclient import TestClient
from redis.exceptions import ConnectionError

from app.main import app


def test_redis_health_success(monkeypatch):

    redis_client = Mock()
    redis_client.ping.return_value = True

    monkeypatch.setattr(
        "app.main.get_redis",
        lambda: redis_client,
    )

    with TestClient(app) as client:

        response = client.get("/health/redis")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy",
        "redis": "connected",
    }


def test_redis_health_unavailable(monkeypatch):

    redis_client = Mock()

    redis_client.ping.side_effect = ConnectionError(
        "Connection failed"
    )

    monkeypatch.setattr(
        "app.main.get_redis",
        lambda: redis_client,
    )

    with TestClient(app) as client:

        response = client.get("/health/redis")

    assert response.status_code == 503


def test_redis_health_ping_failed(monkeypatch):

    redis_client = Mock()
    redis_client.ping.return_value = False

    monkeypatch.setattr(
        "app.main.get_redis",
        lambda: redis_client,
    )

    with TestClient(app) as client:

        response = client.get("/health/redis")

    assert response.status_code == 503