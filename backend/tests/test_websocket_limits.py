
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.websockets.auth import WebSocketAuthContext

from app.websockets.rate_limiter import MessageRateLimiter

from app.websockets.connection_manager import (
    ConnectionManager,
    ConnectionLimitError,
)


class FakeClock:

    def __init__(self):

        self.seconds = 0.0

    def now(self):

        return self.seconds

    def advance(self, seconds):

        self.seconds += seconds


def make_auth(user_id=1):

    return WebSocketAuthContext(
        user_id=user_id,

        session_id=uuid4(),

        token_expires_at=(
            datetime.now(timezone.utc)
            + timedelta(minutes=15)
        ),
    )


def test_initial_message_burst():

    clock = FakeClock()

    limiter = MessageRateLimiter(
        rate=4,
        burst=3,
        clock=clock.now,
    )

    assert limiter.allow() is True
    assert limiter.allow() is True
    assert limiter.allow() is True
    assert limiter.allow() is False


def test_token_refill():

    clock = FakeClock()

    limiter = MessageRateLimiter(
        rate=4,
        burst=1,
        clock=clock.now,
    )

    assert limiter.allow() is True
    assert limiter.allow() is False

    clock.advance(0.25)

    assert limiter.allow() is True


def test_refill_respects_capacity():

    clock = FakeClock()

    limiter = MessageRateLimiter(
        rate=10,
        burst=2,
        clock=clock.now,
    )

    clock.advance(100)

    assert limiter.allow() is True
    assert limiter.allow() is True
    assert limiter.allow() is False


def test_independent_rate_limiters():

    clock = FakeClock()

    first = MessageRateLimiter(
        rate=1,
        burst=1,
        clock=clock.now,
    )

    second = MessageRateLimiter(
        rate=1,
        burst=1,
        clock=clock.now,
    )

    assert first.allow() is True
    assert first.allow() is False

    assert second.allow() is True


def test_global_connection_limit():

    manager = ConnectionManager(
        max_connections=1,
    )

    manager.register(
        MagicMock(),
        make_auth(user_id=1),
    )

    with pytest.raises(ConnectionLimitError):

        manager.register(
            MagicMock(),
            make_auth(user_id=2),
        )


def test_per_user_connection_limit():

    manager = ConnectionManager(
        max_connections=10,
        max_per_user=1,
    )

    manager.register(
        MagicMock(),
        make_auth(user_id=1),
    )

    with pytest.raises(ConnectionLimitError):

        manager.register(
            MagicMock(),
            make_auth(user_id=1),
        )


def test_pending_auth_limit():

    manager = ConnectionManager(
        max_connections=10,
        max_pending_auth=1,
    )

    assert manager.reserve_auth_slot() is True

    assert manager.reserve_auth_slot() is False

    manager.release_auth_slot()

    assert manager.pending_auth_count == 0

    assert manager.reserve_auth_slot() is True


def test_pending_and_active_connection_limit():

    manager = ConnectionManager(
        max_connections=2,
    )

    manager.register(
        MagicMock(),
        make_auth(user_id=1),
    )

    assert manager.reserve_auth_slot() is True

    assert manager.reserve_auth_slot() is False
