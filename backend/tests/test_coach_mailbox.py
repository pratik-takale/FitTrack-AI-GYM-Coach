import asyncio

from uuid import uuid4

from app.schemas.coach import CoachFeedbackResponse

from app.websockets.coach_mailbox import (
    CoachMailbox,
    poll_coach_feedback,
)

def make_feedback(
    event_type="set_started",
    set_id=2,
):

    return CoachFeedbackResponse(
        event_id=uuid4(),
        session_id=1,
        set_id=set_id,
        event_type=event_type,
        message="Keep your movements controlled.",
        source="fallback",
    )

def make_mailbox():

    mailbox = CoachMailbox()

    mailbox.bind(
        session_id=1,
        set_id=2,
        stream_token="test-stream",
    )

    return mailbox

def test_mailbox_delivery():

    mailbox = make_mailbox()

    feedback = make_feedback()

    callback = mailbox.delivery_callback()

    callback(feedback)

    assert mailbox.has_pending is True

    assert mailbox.drain() == [feedback]

    assert mailbox.has_pending is False

def test_old_connection_feedback_ignored():

    mailbox = make_mailbox()

    old_callback = mailbox.delivery_callback()

    mailbox.bind(
        session_id=1,
        set_id=3,
        stream_token="new-stream",
    )

    old_callback(make_feedback())

    assert mailbox.drain() == []

def test_wrong_set_feedback_ignored():

    mailbox = make_mailbox()

    callback = mailbox.delivery_callback()

    callback(
        make_feedback(set_id=999)
    )

    assert mailbox.drain() == []

def test_completion_discards_old_feedback():

    mailbox = make_mailbox()

    callback = mailbox.delivery_callback()

    callback(make_feedback())

    mailbox.mark_completed()

    callback(make_feedback())

    completion = make_feedback(
        event_type="set_completed"
    )

    callback(completion)

    assert mailbox.drain() == [completion]

def test_mailbox_poll_success(monkeypatch):

    mailbox = make_mailbox()

    feedback = make_feedback()

    mailbox.delivery_callback()(feedback)

    monkeypatch.setattr(
        "app.websockets.coach_mailbox.validate_delivery_context",
        lambda user_id, context: True,
    )

    response = asyncio.run(
        poll_coach_feedback(mailbox, 1)
    )

    assert response.type == "coach_feedback"

    assert response.items == [feedback]

    assert mailbox.has_pending is False

def test_stale_stream_feedback_rejected(monkeypatch):

    mailbox = make_mailbox()

    mailbox.delivery_callback()(
        make_feedback()
    )

    monkeypatch.setattr(
        "app.websockets.coach_mailbox.validate_delivery_context",
        lambda user_id, context: False,
    )

    response = asyncio.run(
        poll_coach_feedback(mailbox, 1)
    )

    assert response.items == []

    assert mailbox.context is None