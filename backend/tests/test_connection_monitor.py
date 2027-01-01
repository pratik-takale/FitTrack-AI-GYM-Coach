
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from app.websockets.auth import WebSocketAuthContext

from app.websockets.connection_monitor import ConnectionMonitor


class FakeClock:

    def __init__(self):

        self.seconds = 0.0

        self.start_time = datetime.now(timezone.utc)

    def monotonic(self):

        return self.seconds

    def utc_now(self):

        return self.start_time + timedelta(
            seconds=self.seconds
        )

    def advance(self, seconds):

        self.seconds += seconds


def make_monitor(token_lifetime=900):

    clock = FakeClock()

    auth = WebSocketAuthContext(
        user_id=1,

        session_id=uuid4(),

        token_expires_at=(
            clock.utc_now()
            + timedelta(seconds=token_lifetime)
        ),
    )

    monitor = ConnectionMonitor(
        auth=auth,

        idle_timeout_seconds=30,

        recheck_seconds=10,

        clock=clock.monotonic,

        utc_now=clock.utc_now,
    )

    return monitor, clock


def test_initial_connection():

    monitor, _ = make_monitor()

    assert monitor.token_expired() is False

    assert monitor.idle_expired() is False

    assert monitor.session_recheck_due() is False

    assert monitor.next_wait_seconds() == 10


def test_idle_timeout():

    monitor, clock = make_monitor()

    clock.advance(30)

    assert monitor.idle_expired() is True


def test_activity_resets_idle_timeout():

    monitor, clock = make_monitor()

    clock.advance(20)

    monitor.mark_activity()

    clock.advance(20)

    assert monitor.idle_expired() is False


def test_session_recheck():

    monitor, clock = make_monitor()

    clock.advance(10)

    assert monitor.session_recheck_due() is True

    monitor.mark_rechecked()

    assert monitor.session_recheck_due() is False


def test_recheck_does_not_reset_idle():

    monitor, clock = make_monitor()

    clock.advance(20)

    monitor.mark_rechecked()

    clock.advance(10)

    assert monitor.idle_expired() is True


def test_token_expiration():

    monitor, clock = make_monitor(
        token_lifetime=5
    )

    assert monitor.next_wait_seconds() == 5

    clock.advance(5)

    assert monitor.token_expired() is True
