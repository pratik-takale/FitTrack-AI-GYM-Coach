from types import SimpleNamespace
from unittest.mock import Mock

from app.schemas.coach import CoachEventType

from app.schemas.workout import WorkoutProgressResponse

from app.schemas.websocket import (
    WorkoutSetStartedMessage,
    WorkoutSessionDetectionMessage,
)

from app.websockets.coach_events import CoachEventTracker

from app.websockets.coach_dispatcher import (
    dispatch_coaching_events,
)


def make_progress(**overrides):

    data = {
        "session_id": 1,
        "exercise_slug": "squat",
        "status": "active",
        "target_sets": 3,
        "sets_completed": 0,
        "current_set_number": 1,
        "current_set_reps": 0,
        "reps_per_set": 10,
        "total_reps": 0,
        "progress_percent": 0.0,
    }

    data.update(overrides)

    return WorkoutProgressResponse(**data)


def make_start(progress=None):

    return WorkoutSetStartedMessage(
        session_id=1,
        set_id=2,
        smoothing_mode="landmark",
        progress=progress or make_progress(),
    )


def make_detection(
    progress=None,
    pose_detected=True,
    form_events=None,
    set_completed=False,
    workout_completed=False,
):

    result = SimpleNamespace(
        pose_detected=pose_detected,
        form_events=form_events or [],
    )

    # Isolate event mapping from detection schema tests.
    return WorkoutSessionDetectionMessage.model_construct(
        session_id=1,
        set_id=2,
        timestamp_ms=1000,
        result=result,
        progress=progress or make_progress(),
        set_completed=set_completed,
        workout_completed=workout_completed,
    )


def test_workout_started_event():

    tracker = CoachEventTracker()

    events = tracker.events_for(
        make_start()
    )

    assert len(events) == 1

    assert (
        events[0].event_type
        == CoachEventType.WORKOUT_STARTED
    )


def test_next_set_started():

    tracker = CoachEventTracker()

    progress = make_progress(
        current_set_number=2,
        sets_completed=1,
        total_reps=10,
    )

    events = tracker.events_for(
        make_start(progress)
    )

    assert (
        events[0].event_type
        == CoachEventType.SET_STARTED
    )


def test_resume_saved_workout():

    tracker = CoachEventTracker()

    progress = make_progress(
        current_set_reps=5,
        total_reps=5,
    )

    events = tracker.events_for(
        make_start(progress)
    )

    assert (
        events[0].event_type
        == CoachEventType.SET_STARTED
    )

    assert events[0].completed_reps == 5


def test_set_completed_event():

    tracker = CoachEventTracker()

    progress = make_progress(
        current_set_number=2,
        sets_completed=1,
        total_reps=10,
    )

    events = tracker.events_for(
        make_detection(
            progress=progress,
            set_completed=True,
        )
    )

    assert (
        events[0].event_type
        == CoachEventType.SET_COMPLETED
    )

    assert events[0].set_number == 1

    assert events[0].completed_reps == 10


def test_workout_completed_priority():

    tracker = CoachEventTracker()

    progress = make_progress(
        status="completed",
        sets_completed=3,
        current_set_number=None,
        total_reps=30,
        progress_percent=100,
    )

    events = tracker.events_for(
        make_detection(
            progress=progress,
            set_completed=True,
            workout_completed=True,
        )
    )

    assert len(events) == 1

    assert (
        events[0].event_type
        == CoachEventType.WORKOUT_COMPLETED
    )


def test_confirmed_form_event():

    tracker = CoachEventTracker()

    issue = SimpleNamespace(
        code="TORSO_TILT_CHANGE"
    )

    events = tracker.events_for(
        make_detection(
            form_events=[issue]
        )
    )

    assert len(events) == 1

    assert (
        events[0].event_type
        == CoachEventType.FORM_ISSUE
    )


def test_unknown_form_event_ignored():

    tracker = CoachEventTracker()

    issue = SimpleNamespace(
        code="UNKNOWN_ISSUE"
    )

    events = tracker.events_for(
        make_detection(
            form_events=[issue]
        )
    )

    assert events == []


def test_missing_pose_transition():

    tracker = CoachEventTracker()

    missing = make_detection(
        pose_detected=False
    )

    first = tracker.events_for(missing)

    second = tracker.events_for(missing)

    assert len(first) == 1

    assert (
        first[0].event_type
        == CoachEventType.NO_POSE_DETECTED
    )

    assert second == []

    tracker.events_for(
        make_detection(pose_detected=True)
    )

    third = tracker.events_for(missing)

    assert len(third) == 1


def test_normal_frame_skips_coaching():

    tracker = CoachEventTracker()

    events = tracker.events_for(
        make_detection()
    )

    assert events == []


def test_dispatch_event_to_pipeline():

    tracker = CoachEventTracker()

    pipeline = Mock()

    pipeline.submit.return_value = True

    count = dispatch_coaching_events(
        pipeline=pipeline,
        tracker=tracker,
        user_id=1,
        response=make_start(),
        deliver=Mock(),
    )

    assert count == 1

    pipeline.submit.assert_called_once()