import json
import time
import asyncio
from app.models.coach_feedback import CoachFeedback
from unittest.mock import AsyncMock

from app.main import app
from app.schemas.coach import CoachFeedbackResponse
from app.services.coach_admission import CoachAdmission
from app.services.coach_service import CoachService
from app.services.coach_pipeline import CoachPipeline
from app.services.coach_feedback_service import (
    persist_coach_feedback,
)
from pathlib import Path
from uuid import uuid4
from unittest.mock import Mock
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import select, delete
from redis.exceptions import ConnectionError

from app.main import app
from app.db.session import SessionLocal, engine

from app.models.user import User
from app.models.workout_session import WorkoutSession
from app.models.workout_set import WorkoutSet
from app.models.form_event import FormEvent

from app.schemas.pose import PoseFrame
from app.schemas.replay import PoseSequence
from app.schemas.detection import FormIssueEvent

from app.services import workout_service

BASE_URL = "/api/v1/workouts"

WS_URL = "/api/v1/ws/workout"

WS_ORIGIN = {
    "origin": "http://localhost:5173"
}

WORKOUT_PAYLOAD = {
    "exercise_slug": "squat",
    "target_sets": 3,
    "reps_per_set": 10,
}


# ============================================================
# PERSISTENT WORKOUT TEST HELPERS
# ============================================================

def create_test_workout(
    client,
    headers,
    target_sets=1,
    reps_per_set=2,
):

    response = client.post(
        BASE_URL,
        headers=headers,
        json={
            "exercise_slug": "squat",
            "target_sets": target_sets,
            "reps_per_set": reps_per_set,
        },
    )

    assert response.status_code == 201

    return response.json()


def authenticate_workout_socket(ws, headers):

    token = headers["Authorization"].split(" ", 1)[1]

    ws.send_json(
        {
            "type": "auth",
            "access_token": token,
        }
    )

    response = ws.receive_json()

    assert response["type"] == "authenticated"


def start_saved_set(ws, session_id, set_id):

    ws.send_json(
        {
            "type": "start_session",
            "session_id": session_id,
            "set_id": set_id,
            "smoothing_mode": "landmark",
        }
    )

    return ws.receive_json()


def replay_until(ws, condition):

    fixture_path = (
        Path(__file__).parent
        / "fixtures"
        / "pose"
        / "squat_sample.json"
    )

    sequence = PoseSequence.model_validate_json(
        fixture_path.read_text(encoding="utf-8")
    )

    last_response = None

    for frame in sequence.frames:

        if isinstance(frame, PoseFrame):

            message = {
                "type": "pose",
                "frame": frame.model_dump(mode="json"),
            }

        else:

            message = {
                "type": "no_pose",
                "timestamp_ms": frame.timestamp_ms,
            }

        time.sleep(0.05)

        ws.send_json(message)

        last_response = ws.receive_json()

        if last_response["type"] == "error":

            return last_response

        assert last_response["type"] == "session_detection"

        if condition(last_response):

            return last_response

        if last_response["set_completed"]:

            return last_response

    return last_response


# ============================================================
# FIXTURES
# ============================================================

@pytest.fixture
def workout_client():

    assert engine.url.database == "fittrack_test_db", (
        "Workout API tests require the testing database"
    )

    with TestClient(app) as client:

        yield client

@pytest.fixture
def make_auth(workout_client):

    created_emails = []

    def create_authenticated_user():

        unique_id = uuid4().hex[:12]

        email = f"workout_{unique_id}@example.com"

        password = "FittrackTest!123"

        created_emails.append(email)

        response = workout_client.post(
            "/api/v1/auth/register",
            json={
                "username": f"gym_{unique_id}",
                "email": email,
                "password": password,
            },
        )

        assert response.status_code in (200, 201)

        response = workout_client.post(
            "/api/v1/auth/login",
            json={
                "email": email,
                "password": password,
            },
        )

        assert response.status_code == 200

        token = response.json()["access_token"]

        return {
            "Authorization": f"Bearer {token}"
        }

    yield create_authenticated_user

    with SessionLocal() as db:

        for email in created_emails:

            user_id = db.scalar(
                select(User.id).where(
                    User.email == email
                )
            )

            if user_id is None:
                continue

            session_ids = select(
                WorkoutSession.id
            ).where(
                WorkoutSession.user_id == user_id
            )

            set_ids = select(
                WorkoutSet.id
            ).where(
                WorkoutSet.session_id.in_(session_ids)
            )

                        # Delete coach feedback first.
            db.execute(
                delete(CoachFeedback).where(
                    CoachFeedback.session_id.in_(session_ids)
                )
            )

            # Delete form events.
            db.execute(
                delete(FormEvent).where(
                    FormEvent.set_id.in_(set_ids)
                )
            )

            # Delete workout sets.
            db.execute(
                delete(WorkoutSet).where(
                    WorkoutSet.session_id.in_(session_ids)
                )
            )

            # Delete workout sessions.
            db.execute(
                delete(WorkoutSession).where(
                    WorkoutSession.user_id == user_id
                )
            )

            # Delete user.
            db.execute(
                delete(User).where(
                    User.id == user_id
                )
            )

        db.commit()

@pytest.fixture
def auth_headers(make_auth):

    return make_auth()


@pytest.fixture
def created_workout(
    workout_client,
    auth_headers,
):

    response = workout_client.post(
        BASE_URL,
        headers=auth_headers,
        json=WORKOUT_PAYLOAD,
    )

    assert response.status_code == 201

    return response.json()
def test_persistent_ws_complete_workout(
    workout_client,
    auth_headers,
):

    workout = create_test_workout(
        workout_client,
        auth_headers,
        target_sets=2,
        reps_per_set=1,
    )

    session_id = workout["id"]

    with workout_client.websocket_connect(
        WS_URL,
        headers=WS_ORIGIN,
    ) as ws:

        authenticate_workout_socket(ws, auth_headers)

        for workout_set in workout["workout_sets"]:

            started = start_saved_set(
                ws,
                session_id,
                workout_set["id"],
            )

            assert started["type"] == "set_started"

            result = replay_until(
                ws,
                lambda r: r["set_completed"],
            )

            assert result["set_completed"] is True

        assert result["workout_completed"] is True

    response = workout_client.get(
        f"{BASE_URL}/{session_id}",
        headers=auth_headers,
    )

    assert response.status_code == 200

    assert response.json()["status"] == "completed"

    assert all(
        item["completed_reps"] == 1
        for item in response.json()["workout_sets"]
    )


def test_persistent_ws_reconnection(
    workout_client,
    auth_headers,
):

    workout = create_test_workout(
        workout_client,
        auth_headers,
        reps_per_set=2,
    )

    session_id = workout["id"]

    set_id = workout["workout_sets"][0]["id"]

    with workout_client.websocket_connect(
        WS_URL,
        headers=WS_ORIGIN,
    ) as ws:

        authenticate_workout_socket(ws, auth_headers)

        started = start_saved_set(
            ws,
            session_id,
            set_id,
        )

        assert started["type"] == "set_started"

        result = replay_until(
            ws,
            lambda r: r["progress"]["total_reps"] >= 1,
        )

        assert result["progress"]["total_reps"] == 1

    response = workout_client.get(
        f"{BASE_URL}/{session_id}/progress",
        headers=auth_headers,
    )

    assert response.json()["total_reps"] == 1

    with workout_client.websocket_connect(
        WS_URL,
        headers=WS_ORIGIN,
    ) as ws:

        authenticate_workout_socket(ws, auth_headers)

        started = start_saved_set(
            ws,
            session_id,
            set_id,
        )

        assert started["type"] == "set_started"

        assert started["progress"]["current_set_reps"] == 1

        result = replay_until(
            ws,
            lambda r: r["workout_completed"],
        )

        assert result["workout_completed"] is True

        assert result["progress"]["total_reps"] == 2


def test_persistent_ws_stale_stream(
    workout_client,
    auth_headers,
):

    workout = create_test_workout(
        workout_client,
        auth_headers,
        reps_per_set=3,
    )

    session_id = workout["id"]

    set_id = workout["workout_sets"][0]["id"]

    with workout_client.websocket_connect(
        WS_URL,
        headers=WS_ORIGIN,
    ) as old_ws:

        authenticate_workout_socket(old_ws, auth_headers)

        started = start_saved_set(
            old_ws,
            session_id,
            set_id,
        )

        assert started["type"] == "set_started"

        with workout_client.websocket_connect(
            WS_URL,
            headers=WS_ORIGIN,
        ) as new_ws:

            authenticate_workout_socket(
                new_ws,
                auth_headers,
            )

            started = start_saved_set(
                new_ws,
                session_id,
                set_id,
            )

            assert started["type"] == "set_started"

            result = replay_until(
                old_ws,
                lambda r: False,
            )

            assert result["type"] == "error"

            assert result["code"] == "STALE_WORKOUT_STREAM"

            result = replay_until(
                new_ws,
                lambda r: r["progress"]["total_reps"] >= 1,
            )

            assert result["progress"]["total_reps"] == 1


def test_persistent_ws_unauthorized_workout(
    workout_client,
    created_workout,
    make_auth,
):

    other_headers = make_auth()

    with workout_client.websocket_connect(
        WS_URL,
        headers=WS_ORIGIN,
    ) as ws:

        authenticate_workout_socket(ws, other_headers)

        result = start_saved_set(
            ws,
            created_workout["id"],
            created_workout["workout_sets"][0]["id"],
        )

        assert result["type"] == "error"

        assert result["code"] == "WORKOUT_NOT_FOUND"


def test_persistent_ws_cancelled_workout(
    workout_client,
    auth_headers,
):

    workout = create_test_workout(
        workout_client,
        auth_headers,
    )

    session_id = workout["id"]

    set_id = workout["workout_sets"][0]["id"]

    with workout_client.websocket_connect(
        WS_URL,
        headers=WS_ORIGIN,
    ) as ws:

        authenticate_workout_socket(ws, auth_headers)

        started = start_saved_set(
            ws,
            session_id,
            set_id,
        )

        assert started["type"] == "set_started"

        response = workout_client.post(
            f"{BASE_URL}/{session_id}/cancel",
            headers=auth_headers,
        )

        assert response.status_code == 200

        result = replay_until(
            ws,
            lambda r: False,
        )

        assert result["type"] == "error"

        assert result["code"] == "INVALID_WORKOUT_STATE"

    response = workout_client.get(
        f"{BASE_URL}/{session_id}/progress",
        headers=auth_headers,
    )

    assert response.json()["status"] == "cancelled"

    assert response.json()["total_reps"] == 0
# ==========================
# REST API Tests
# ==========================


def test_create_workout_api(created_workout):

    assert created_workout["status"] == "active"
    assert len(created_workout["workout_sets"]) == 3
    assert created_workout["workout_sets"][0]["target_reps"] == 10


def test_get_workout_details(
    workout_client, auth_headers, created_workout
):

    session_id = created_workout["id"]

    response = workout_client.get(
        f"{BASE_URL}/{session_id}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == session_id


def test_get_workout_progress(
    workout_client, auth_headers, created_workout
):

    session_id = created_workout["id"]

    response = workout_client.get(
        f"{BASE_URL}/{session_id}/progress",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["total_reps"] == 0
    assert response.json()["progress_percent"] == 0


def test_active_workouts(
    workout_client, auth_headers, created_workout
):

    response = workout_client.get(
        f"{BASE_URL}/active",
        headers=auth_headers,
    )

    assert response.status_code == 200

    assert any(
        item["id"] == created_workout["id"]
        for item in response.json()
    )


def test_workout_history(
    workout_client, auth_headers, created_workout
):

    response = workout_client.get(
        f"{BASE_URL}?page=1&page_size=10",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert len(response.json()["items"]) == 1


def test_cancel_workout_api(
    workout_client, auth_headers, created_workout
):

    session_id = created_workout["id"]

    response = workout_client.post(
        f"{BASE_URL}/{session_id}/cancel",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


def test_workout_without_authentication(workout_client):

    response = workout_client.post(
        BASE_URL,
        json={
            "exercise_slug": "squat",
            "target_sets": 3,
            "reps_per_set": 10,
        },
    )

    assert response.status_code == 401


def test_other_user_cannot_access_workout(
    workout_client, created_workout, make_auth
):

    other_headers = make_auth()
    session_id = created_workout["id"]

    response = workout_client.get(
        f"{BASE_URL}/{session_id}",
        headers=other_headers,
    )

    assert response.status_code == 404

    response = workout_client.post(
        f"{BASE_URL}/{session_id}/cancel",
        headers=other_headers,
    )

    assert response.status_code == 404


def test_invalid_workout_request(
    workout_client, auth_headers
):

    response = workout_client.post(
        BASE_URL,
        headers=auth_headers,
        json={
            "exercise_slug": "squat",
            "target_sets": 0,
            "reps_per_set": 10,
        },
    )

    assert response.status_code == 422


# ==========================
# Redis Failure Tests
# ==========================


def test_persistent_ws_redis_unavailable(
    workout_client, auth_headers, monkeypatch
):

    redis_client = Mock()

    redis_client.set.side_effect = ConnectionError(
        "Redis unavailable"
    )

    monkeypatch.setattr(
        "app.services.workout_cache.get_redis",
        lambda: redis_client,
    )

    workout = create_test_workout(
        workout_client,
        auth_headers,
        target_sets=1,
        reps_per_set=1,
    )

    session_id = workout["id"]
    set_id = workout["workout_sets"][0]["id"]

    with workout_client.websocket_connect(
        WS_URL,
        headers=WS_ORIGIN,
    ) as ws:

        authenticate_workout_socket(ws, auth_headers)

        started = start_saved_set(ws, session_id, set_id)

        assert started["type"] == "set_started"

        result = replay_until(
            ws,
            lambda r: r["workout_completed"],
        )

        assert result["workout_completed"] is True
        assert result["progress"]["total_reps"] == 1

    response = workout_client.get(
        f"{BASE_URL}/{session_id}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "completed"

    assert (
        response.json()["workout_sets"][0]["completed_reps"]
        == 1
    )

    assert redis_client.set.call_count >= 2


def test_persistent_ws_redis_recovery(
    workout_client, auth_headers, monkeypatch
):

    redis_client = Mock()

    redis_client.set.side_effect = ConnectionError(
        "Redis temporarily unavailable"
    )

    monkeypatch.setattr(
        "app.services.workout_cache.get_redis",
        lambda: redis_client,
    )

    workout = create_test_workout(
        workout_client,
        auth_headers,
        target_sets=1,
        reps_per_set=1,
    )

    session_id = workout["id"]
    set_id = workout["workout_sets"][0]["id"]

    with workout_client.websocket_connect(
        WS_URL,
        headers=WS_ORIGIN,
    ) as ws:

        authenticate_workout_socket(ws, auth_headers)

        started = start_saved_set(ws, session_id, set_id)

        assert started["type"] == "set_started"
        assert redis_client.set.call_count >= 1

        redis_client.set.side_effect = None
        redis_client.set.return_value = True

        result = replay_until(
            ws,
            lambda r: r["workout_completed"],
        )

        assert result["workout_completed"] is True

    cached_data = json.loads(
        redis_client.set.call_args.kwargs["value"]
    )

    assert cached_data["session_id"] == session_id
    assert cached_data["total_reps"] == 1
    assert cached_data["status"] == "completed"


# ==========================
# Concurrency Test
# ==========================


def test_concurrent_workout_updates(
    workout_client, auth_headers
):

    workout = create_test_workout(
        workout_client,
        auth_headers,
        target_sets=1,
        reps_per_set=3,
    )

    session_id = workout["id"]
    user_id = workout["user_id"]
    set_id = workout["workout_sets"][0]["id"]

    token = str(uuid4())

    with SessionLocal() as db:

        workout_service.start_set(
            db=db,
            session_id=session_id,
            user_id=user_id,
            set_id=set_id,
            stream_token=token,
        )

    barrier = Barrier(2, timeout=10)

    def update_progress(reps):

        event = FormIssueEvent(
            code="TORSO_TILT_CHANGE",
            timestamp_ms=1000,
            duration_ms=400,
        )

        with SessionLocal() as db:

            barrier.wait()

            workout_service.record_reps(
                db=db,
                session_id=session_id,
                user_id=user_id,
                set_id=set_id,
                completed_reps=reps,
                stream_token=token,
                form_events=[event],
            )

    with ThreadPoolExecutor(max_workers=2) as executor:

        first = executor.submit(update_progress, 2)
        second = executor.submit(update_progress, 1)

        first.result(timeout=15)
        second.result(timeout=15)

    response = workout_client.get(
        f"{BASE_URL}/{session_id}/progress",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["total_reps"] == 2

    with SessionLocal() as db:

        events = db.scalars(
            select(FormEvent).where(
                FormEvent.set_id == set_id
            )
        ).all()

        assert len(events) == 1
@pytest.fixture
def integration_coach_pipeline(
    workout_client,
    auth_headers,
    monkeypatch,
):
    async def fake_generate_feedback(event):
        return CoachFeedbackResponse(
            event_id=event.event_id,
            session_id=event.session_id,
            set_id=event.set_id,
            event_type=event.event_type,
            message="Great work! Keep your movements controlled.",
            source="llm",
            model_name="test-model",
        )

    llm = AsyncMock()

    llm.generate_feedback.side_effect = (
        fake_generate_feedback
    )

    monkeypatch.setattr(
        "app.services.coach_service.admit_coach_event",
        lambda *args, **kwargs: CoachAdmission.ALLOW_LLM,
    )

    async def install_pipeline():

        pipeline = CoachPipeline(
            coach_service=CoachService(
                llm_service=llm,
            ),
            queue_size=8,
            worker_count=1,
            persist_feedback=persist_coach_feedback,
        )

        pipeline.start()

        app.state.coach_pipeline = pipeline

        return pipeline

    pipeline = workout_client.portal.call(
        install_pipeline
    )

    try:
        yield pipeline, llm

    finally:

        async def shutdown_pipeline():

            app.state.coach_pipeline = None

            await pipeline.close()

        workout_client.portal.call(
            shutdown_pipeline
        )
def wait_for_coaching(client, pipeline):

    async def wait():

        await asyncio.wait_for(
            pipeline.wait_until_idle(),
            timeout=5,
        )

    client.portal.call(wait)

def poll_coaching(websocket):

    websocket.send_json({
        "type": "coach_poll",
    })

    response = websocket.receive_json()

    assert response["type"] == "coach_feedback"

    return response["items"]
def test_coach_e2e_workout_started(
    workout_client,
    auth_headers,
    integration_coach_pipeline,
):

    pipeline, llm = integration_coach_pipeline

    workout = create_test_workout(
        workout_client,
        auth_headers,
        target_sets=1,
        reps_per_set=2,
    )

    session_id = workout.get(
        "id",
        workout.get("session_id"),
    )

    sets = workout.get(
        "sets",
        workout.get("workout_sets"),
    )

    set_id = sets[0]["id"]

    with workout_client.websocket_connect(
        WS_URL,
        headers=WS_ORIGIN,
    ) as ws:

        authenticate_workout_socket(
            ws,
            auth_headers,
        )

        started = start_saved_set(
            ws,
            session_id,
            set_id,
        )

        assert started["type"] == "set_started"

        wait_for_coaching(
            workout_client,
            pipeline,
        )

        items = poll_coaching(ws)

        print("COACH FEEDBACK ITEMS:", items)

        print(
        "LLM CALL COUNT:",
        llm.generate_feedback.await_count,
)

        history_debug = workout_client.get(
        f"{BASE_URL}/{session_id}/coach-feedback",
        headers=auth_headers,
)

        print("HISTORY STATUS:", history_debug.status_code)
        print("HISTORY RESPONSE:", history_debug.json())

        assert len(items) == 1

        feedback = items[0]

        assert feedback["event_type"] == "workout_started"

        assert feedback["source"] == "llm"

        assert feedback["session_id"] == session_id

        assert feedback["set_id"] == set_id

        assert feedback["message"]

        assert poll_coaching(ws) == []

    llm.generate_feedback.assert_awaited_once()

    history = workout_client.get(
        f"{BASE_URL}/{session_id}/coach-feedback",
        headers=auth_headers,
    )

    assert history.status_code == 200

    data = history.json()

    assert data["total"] >= 1

    assert any(
        item["event_id"] == feedback["event_id"]
        for item in data["items"]
    )
def test_coach_e2e_workout_completed(
    workout_client,
    auth_headers,
    integration_coach_pipeline,
):
    pipeline, llm = integration_coach_pipeline

    workout = create_test_workout(
        workout_client,
        auth_headers,
        target_sets=1,
        reps_per_set=1,
    )

    session_id = workout.get(
        "id",
        workout.get("session_id"),
    )

    sets = workout.get(
        "sets",
        workout.get("workout_sets"),
    )

    set_id = sets[0]["id"]

    with workout_client.websocket_connect(
        WS_URL,
        headers=WS_ORIGIN,
    ) as ws:

        authenticate_workout_socket(
            ws,
            auth_headers,
        )

        start_saved_set(
            ws,
            session_id,
            set_id,
        )

        wait_for_coaching(
            workout_client,
            pipeline,
        )

        poll_coaching(ws)

        result = replay_until(
            ws,
            lambda response: response.get(
                "workout_completed",
                False,
            ),
        )

        assert result["workout_completed"] is True

        wait_for_coaching(
            workout_client,
            pipeline,
        )

        items = poll_coaching(ws)

        assert any(
            item["event_type"] == "workout_completed"
            for item in items
        )

    history = workout_client.get(
        f"{BASE_URL}/{session_id}/coach-feedback",
        headers=auth_headers,
    )

    assert history.status_code == 200

    events = {
        item["event"]
        for item in history.json()["items"]
    }

    assert "workout_started" in events
    assert "workout_completed" in events
    assert llm.generate_feedback.await_count >= 2