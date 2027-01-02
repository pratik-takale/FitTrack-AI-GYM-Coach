from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest

from sqlalchemy import delete, select

from app.core.config import settings
from app.db.session import engine, SessionLocal

from app.models.user import User
from app.models.exercise import Exercise
from app.models.workout_session import WorkoutSession
from app.models.workout_set import WorkoutSet
from app.models.auth_session import AuthSession, RefreshToken


DASHBOARD_URL = "/api/v1/dashboard/summary"


# --------------------------------------------------
# Test database protection
# --------------------------------------------------

@pytest.fixture(scope="module", autouse=True)
def verify_test_database():

    assert settings.APP_ENV == "testing", (
        "Dashboard tests require testing environment"
    )

    assert engine.url.database == "fittrack_test_db", (
        "Dashboard tests require fittrack_test_db"
    )


# --------------------------------------------------
# Test data fixture
# --------------------------------------------------

@pytest.fixture
def dashboard_data(client):

    user_ids = []

    exercise_id = None

    identifier = uuid4().hex[:12]

    try:

        with SessionLocal() as db:

            exercise = Exercise(
                name=f"Dashboard Exercise {identifier}",
                slug=f"dashboard_{identifier}",
                category="strength",
                difficulty="beginner",
                description="Dashboard integration test",
                is_active=True,
            )

            db.add(exercise)

            db.flush()

            exercise_id = exercise.id

            db.commit()


        def create_account():

            unique_id = uuid4().hex[:12]

            email = f"dashboard_{unique_id}@example.com"

            password = "DashboardTestPassword123!"

            response = client.post(

                "/api/v1/auth/register",

                json={
                    "username": f"dashboard_{unique_id}",
                    "email": email,
                    "password": password,
                },

            )

            assert response.status_code == 201, response.text

            user_id = response.json()["id"]

            user_ids.append(user_id)


            response = client.post(

                "/api/v1/auth/login",

                json={
                    "email": email,
                    "password": password,
                },

            )

            assert response.status_code == 200, response.text

            token = response.json()["access_token"]

            return {

                "id": user_id,

                "headers": {
                    "Authorization": f"Bearer {token}"
                },

            }


        def create_workout(
            user_id,
            status,
            timestamp,
            sets,
        ):

            with SessionLocal() as db:

                workout = WorkoutSession(

                    user_id=user_id,

                    status=status,

                    started_at=timestamp - timedelta(
                        minutes=5
                    ),

                    completed_at=(
                        timestamp
                        if status != "active"
                        else None
                    ),

                )

                db.add(workout)

                db.flush()

                session_id = workout.id


                for number, set_data in enumerate(
                    sets,
                    start=1,
                ):

                    set_status, reps, duration = set_data

                    workout_set = WorkoutSet(

                        session_id=session_id,

                        exercise_id=exercise_id,

                        set_number=number,

                        target_reps=10,

                        completed_reps=reps,

                        duration_seconds=duration,

                        status=set_status,

                        started_at=(
                            timestamp - timedelta(minutes=5)
                            if set_status != "pending"
                            else None
                        ),

                        completed_at=(
                            timestamp
                            if set_status == "completed"
                            else None
                        ),

                        created_at=timestamp - timedelta(
                            minutes=5
                        ),

                    )

                    db.add(workout_set)

                db.commit()

                return session_id


        yield create_account, create_workout


    finally:

        # Delete only records created by this fixture.

        with SessionLocal() as db:

            if user_ids:

                workout_ids = select(
                    WorkoutSession.id
                ).where(
                    WorkoutSession.user_id.in_(user_ids)
                )

                db.execute(
                    delete(WorkoutSet).where(
                        WorkoutSet.session_id.in_(
                            workout_ids
                        )
                    )
                )

                db.execute(
                    delete(WorkoutSession).where(
                        WorkoutSession.user_id.in_(
                            user_ids
                        )
                    )
                )

                auth_session_ids = select(
                    AuthSession.id
                ).where(
                    AuthSession.user_id.in_(user_ids)
                )

                db.execute(
                    delete(RefreshToken).where(
                        RefreshToken.session_id.in_(
                            auth_session_ids
                        )
                    )
                )

                db.execute(
                    delete(AuthSession).where(
                        AuthSession.user_id.in_(user_ids)
                    )
                )

                db.execute(
                    delete(User).where(
                        User.id.in_(user_ids)
                    )
                )

            if exercise_id is not None:

                db.execute(
                    delete(Exercise).where(
                        Exercise.id == exercise_id
                    )
                )

            db.commit()


# --------------------------------------------------
# Authentication
# --------------------------------------------------

def test_dashboard_requires_authentication(client):

    response = client.get(DASHBOARD_URL)

    assert response.status_code == 401


# --------------------------------------------------
# Empty dashboard
# --------------------------------------------------

def test_dashboard_empty_account(
    client,
    dashboard_data,
):

    create_account, _ = dashboard_data

    account = create_account()

    response = client.get(
        DASHBOARD_URL,
        headers=account["headers"],
    )

    assert response.status_code == 200

    data = response.json()

    assert data["stats"] == {

        "total_workouts": 0,

        "active_workouts": 0,

        "total_reps": 0,

        "total_sets": 0,

        "total_duration_seconds": 0.0,

    }

    assert data["recent_workouts"] == []

    assert data["active_workout_id"] is None

    assert len(data["weekly_activity"]) == 7

    assert all(
        day["reps"] == 0
        for day in data["weekly_activity"]
    )


# --------------------------------------------------
# Lifetime statistics
# --------------------------------------------------

def test_dashboard_statistics(
    client,
    dashboard_data,
):

    create_account, create_workout = dashboard_data

    account = create_account()

    now = datetime.now(timezone.utc)


    create_workout(

        account["id"],

        "completed",

        now,

        [
            ("completed", 10, 20.0),
            ("completed", 10, 30.0),
        ],

    )


    active_id = create_workout(

        account["id"],

        "active",

        now,

        [
            ("active", 4, 8.0),
        ],

    )


    create_workout(

        account["id"],

        "cancelled",

        now,

        [
            ("cancelled", 3, 5.0),
        ],

    )


    create_workout(

        account["id"],

        "completed",

        now - timedelta(days=10),

        [
            ("completed", 10, 50.0),
        ],

    )


    response = client.get(
        DASHBOARD_URL,
        headers=account["headers"],
    )

    assert response.status_code == 200

    data = response.json()

    stats = data["stats"]

    assert stats["total_workouts"] == 2

    assert stats["active_workouts"] == 1

    assert stats["total_reps"] == 37

    assert stats["total_sets"] == 3

    assert stats["total_duration_seconds"] == 113.0

    assert data["active_workout_id"] == active_id


# --------------------------------------------------
# Weekly activity
# --------------------------------------------------

def test_dashboard_weekly_activity(
    client,
    dashboard_data,
):

    create_account, create_workout = dashboard_data

    account = create_account()

    now = datetime.now(timezone.utc)


    create_workout(

        account["id"],

        "completed",

        now,

        [
            ("completed", 10, 30.0),
        ],

    )


    create_workout(

        account["id"],

        "completed",

        now - timedelta(days=6),

        [
            ("completed", 10, 20.0),
        ],

    )


    # Outside the seven-day reporting window.

    create_workout(

        account["id"],

        "completed",

        now - timedelta(days=7),

        [
            ("completed", 10, 50.0),
        ],

    )


    response = client.get(
        DASHBOARD_URL,
        headers=account["headers"],
    )

    assert response.status_code == 200

    activity = response.json()["weekly_activity"]

    assert len(activity) == 7

    assert activity[0]["date"] == (
        now.date() - timedelta(days=6)
    ).isoformat()

    assert activity[-1]["date"] == (
        now.date().isoformat()
    )

    assert activity[0]["reps"] == 10

    assert activity[-1]["reps"] == 10

    assert sum(
        day["reps"] for day in activity
    ) == 20

    assert sum(
        day["sets"] for day in activity
    ) == 2

    assert sum(
        day["duration_seconds"]
        for day in activity
    ) == 50.0


# --------------------------------------------------
# User data isolation
# --------------------------------------------------

def test_dashboard_user_isolation(
    client,
    dashboard_data,
):

    create_account, create_workout = dashboard_data

    first_user = create_account()

    second_user = create_account()

    now = datetime.now(timezone.utc)


    first_workout = create_workout(

        first_user["id"],

        "completed",

        now,

        [
            ("completed", 10, 30.0),
        ],

    )


    create_workout(

        second_user["id"],

        "active",

        now,

        [
            ("active", 5, 10.0),
        ],

    )


    response = client.get(
        DASHBOARD_URL,
        headers=first_user["headers"],
    )

    assert response.status_code == 200

    data = response.json()

    assert data["stats"]["total_workouts"] == 1

    assert data["stats"]["total_reps"] == 10

    assert data["stats"]["active_workouts"] == 0

    assert data["active_workout_id"] is None

    assert len(data["recent_workouts"]) == 1

    assert data["recent_workouts"][0]["id"] == (
        first_workout
    )

    assert sum(

        day["reps"]
        for day in data["weekly_activity"]

    ) == 10


    response = client.get(
        DASHBOARD_URL,
        headers=second_user["headers"],
    )

    assert response.status_code == 200

    data = response.json()

    assert data["stats"]["total_workouts"] == 0

    assert data["stats"]["total_reps"] == 5

    assert data["stats"]["active_workouts"] == 1


# --------------------------------------------------
# Recent workout limit and sorting
# --------------------------------------------------

def test_dashboard_recent_workouts(
    client,
    dashboard_data,
):

    create_account, create_workout = dashboard_data

    account = create_account()

    now = datetime.now(timezone.utc)

    session_ids = []


    for day in range(7):

        session_id = create_workout(

            account["id"],

            "completed",

            now - timedelta(days=day),

            [
                ("completed", 10, 30.0),
            ],

        )

        session_ids.append(session_id)


    response = client.get(
        DASHBOARD_URL,
        headers=account["headers"],
    )

    assert response.status_code == 200

    data = response.json()

    recent = data["recent_workouts"]

    assert len(recent) == 5

    assert [
        workout["id"] for workout in recent
    ] == session_ids[:5]

    assert data["stats"]["total_workouts"] == 7


# --------------------------------------------------
# Resume older active workout
# --------------------------------------------------

def test_dashboard_resume_active_workout(
    client,
    dashboard_data,
):

    create_account, create_workout = dashboard_data

    account = create_account()

    now = datetime.now(timezone.utc)


    active_id = create_workout(

        account["id"],

        "active",

        now - timedelta(days=10),

        [
            ("active", 4, 10.0),
        ],

    )


    for day in range(5):

        create_workout(

            account["id"],

            "completed",

            now - timedelta(days=day),

            [
                ("completed", 10, 30.0),
            ],

        )


    response = client.get(
        DASHBOARD_URL,
        headers=account["headers"],
    )

    assert response.status_code == 200

    data = response.json()

    recent_ids = [

        workout["id"]

        for workout in data["recent_workouts"]

    ]

    assert active_id not in recent_ids

    assert data["active_workout_id"] == active_id

    assert data["stats"]["active_workouts"] == 1