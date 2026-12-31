
import pytest

from sqlalchemy.engine import make_url

from app.core.config import settings


PREFIX = settings.API_V1_PREFIX


@pytest.fixture(autouse=True)
def require_test_database():
    if (
        settings.APP_ENV != "testing"
        or make_url(settings.DATABASE_URL).database != "fittrack_test_db"
    ):
        pytest.skip("Dedicated testing database required")


def test_list_exercises(client):
    response = client.get(f"{PREFIX}/exercises/")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) == 5

    slugs = {exercise["slug"] for exercise in data}

    assert slugs == {
        "squat",
        "pushup",
        "biceps_curl",
        "shoulder_press",
        "lunges",
    }


def test_get_exercise_by_slug(client):
    response = client.get(f"{PREFIX}/exercises/squat")

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "Squats"
    assert data["slug"] == "squat"
    assert data["category"] == "Lower Body"


def test_exercise_not_found(client):
    response = client.get(f"{PREFIX}/exercises/invalid")

    assert response.status_code == 404
    assert response.json()["detail"] == "Exercise not found"
