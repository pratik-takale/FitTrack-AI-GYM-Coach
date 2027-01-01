
from typing import Literal

from app.detectors.geometry import landmarks_visible
from app.schemas.pose import PoseFrame


class StableSideSelector:

    def __init__(
        self,
        left_indices: tuple[int, ...],
        right_indices: tuple[int, ...],
        min_visibility: float = 0.7,
    ):

        self.left_indices = left_indices
        self.right_indices = right_indices
        self.min_visibility = min_visibility

        self.side: Literal["left", "right"] | None = None

    def reset(self) -> None:
        self.side = None

    def _valid(
        self,
        frame: PoseFrame,
        indices: tuple[int, ...],
    ) -> bool:

        return landmarks_visible(
            frame,
            *indices,
            min_visibility=self.min_visibility,
        )

    def _confidence(
        self,
        frame: PoseFrame,
        indices: tuple[int, ...],
    ) -> float:

        return min(
            frame.landmarks[index].visibility
            for index in indices
        )

    def select(
        self,
        frame: PoseFrame,
    ) -> Literal["left", "right"] | None:

        left_valid = self._valid(
            frame, self.left_indices
        )

        right_valid = self._valid(
            frame, self.right_indices
        )

        # Keep the currently selected side
        if self.side == "left" and left_valid:
            return self.side

        if self.side == "right" and right_valid:
            return self.side

        # Invalidate the current movement before switching
        if self.side is not None:
            self.reset()
            return None

        if left_valid and right_valid:

            left_score = self._confidence(
                frame, self.left_indices
            )

            right_score = self._confidence(
                frame, self.right_indices
            )

            self.side = (
                "left"
                if left_score >= right_score
                else "right"
            )

        elif left_valid:
            self.side = "left"

        elif right_valid:
            self.side = "right"

        return self.side
