
import time

from typing import Callable

from app.core.config import settings


class MessageRateLimiter:

    def __init__(
        self,
        rate: float = settings.WS_MESSAGES_PER_SECOND,
        burst: int = settings.WS_MESSAGE_BURST,
        clock: Callable[[], float] = time.monotonic,
    ):

        if rate <= 0 or burst <= 0:

            raise ValueError(
                "Invalid rate limiter configuration"
            )

        self.rate = rate

        self.burst = burst

        self._clock = clock

        self._tokens = float(burst)

        self._last_refill = self._clock()

    def allow(self) -> bool:

        now = self._clock()

        elapsed = max(
            0.0,
            now - self._last_refill,
        )

        self._tokens = min(
            self.burst,
            self._tokens + elapsed * self.rate,
        )

        self._last_refill = now

        if self._tokens < 1:

            return False

        self._tokens -= 1

        return True
