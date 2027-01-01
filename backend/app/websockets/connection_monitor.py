
import time

from datetime import datetime, timezone
from typing import Callable

from app.core.config import settings

from app.websockets.auth import WebSocketAuthContext


class ConnectionMonitor:

    def __init__(
        self,
        auth: WebSocketAuthContext,
        idle_timeout_seconds: float = settings.WS_IDLE_TIMEOUT_SECONDS,
        recheck_seconds: float = settings.WS_SESSION_RECHECK_SECONDS,
        clock: Callable[[], float] = time.monotonic,
        utc_now: Callable[[], datetime] | None = None,
    ):

        if idle_timeout_seconds <= 0:

            raise ValueError(
                "Invalid idle timeout"
            )

        if recheck_seconds <= 0:

            raise ValueError(
                "Invalid session recheck interval"
            )

        self.auth = auth

        self.idle_timeout_seconds = idle_timeout_seconds

        self.recheck_seconds = recheck_seconds

        self._clock = clock

        self._utc_now = utc_now or (
            lambda: datetime.now(timezone.utc)
        )

        now = self._clock()

        self._last_activity = now

        self._last_recheck = now

    def mark_activity(self) -> None:

        self._last_activity = self._clock()

    def mark_rechecked(self) -> None:

        self._last_recheck = self._clock()

    def token_expired(self) -> bool:

        return (
            self.auth.token_expires_at
            <= self._utc_now()
        )

    def idle_expired(self) -> bool:

        return (
            self._clock() - self._last_activity
            >= self.idle_timeout_seconds
        )

    def session_recheck_due(self) -> bool:

        return (
            self._clock() - self._last_recheck
            >= self.recheck_seconds
        )

    def next_wait_seconds(self) -> float:

        now = self._clock()

        idle_remaining = (
            self.idle_timeout_seconds
            - (now - self._last_activity)
        )

        recheck_remaining = (
            self.recheck_seconds
            - (now - self._last_recheck)
        )

        token_remaining = (
            self.auth.token_expires_at
            - self._utc_now()
        ).total_seconds()

        return max(
            0.0,
            min(
                idle_remaining,
                recheck_remaining,
                token_remaining,
            ),
        )
