import pytest

from sqlalchemy.engine import make_url

from app.core.config import settings


# Prevent accidental execution against
# the development or production database.

if settings.APP_ENV != "testing":
    raise RuntimeError(
        "Tests require APP_ENV=testing"
    )

if make_url(settings.DATABASE_URL).database != "fittrack_test_db":
    raise RuntimeError(
        "Tests must use fittrack_test_db"
    )


from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client