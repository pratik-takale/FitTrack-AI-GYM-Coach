
import math

from app.schemas.pose import PoseFrame
from app.core.exercise_config import processing_config

Point2D = tuple[float, float]


def get_point(
    frame: PoseFrame,
    index: int,
) -> Point2D:

    landmark = frame.landmarks[index]

    return (
        landmark.x * frame.frame_width,
        landmark.y * frame.frame_height,
    )


def landmarks_visible(
    frame: PoseFrame,
    *indices: int,
    min_visibility: float = processing_config.min_visibility,
) -> bool:

    for index in indices:
        landmark = frame.landmarks[index]

        if landmark.visibility < min_visibility:
            return False

        if (
            landmark.presence is not None
            and landmark.presence < min_visibility
        ):
            return False

        if not (
            0 <= landmark.x <= 1
            and 0 <= landmark.y <= 1
        ):
            return False

    return True


def calculate_angle(
    a: Point2D,
    b: Point2D,
    c: Point2D,
) -> float | None:

    ax = a[0] - b[0]
    ay = a[1] - b[1]

    cx = c[0] - b[0]
    cy = c[1] - b[1]

    magnitude_a = math.hypot(ax, ay)
    magnitude_c = math.hypot(cx, cy)

    if magnitude_a < 1e-8 or magnitude_c < 1e-8:
        return None

    dot = ax * cx + ay * cy

    cross = ax * cy - ay * cx

    return math.degrees(
        math.atan2(abs(cross), dot)
    )


def joint_angle(
    frame: PoseFrame,
    a: int,
    b: int,
    c: int,
    min_visibility: float = processing_config.min_visibility,
) -> float | None:

    if not landmarks_visible(
        frame,
        a,
        b,
        c,
        min_visibility=min_visibility,
    ):
        return None

    return calculate_angle(
        get_point(frame, a),
        get_point(frame, b),
        get_point(frame, c),
    )

def hip_deviation_ratio(
    shoulder: Point2D,
    hip: Point2D,
    ankle: Point2D,
) -> float | None:

    dx = ankle[0] - shoulder[0]
    dy = ankle[1] - shoulder[1]

    body_length = math.hypot(dx, dy)

    if body_length < 1e-8:
        return None

    # Reject nearly vertical body projections.
    if abs(dx) / body_length < 0.5:
        return None

    hx = hip[0] - shoulder[0]
    hy = hip[1] - shoulder[1]

    projection = (
        hx * dx + hy * dy
    ) / (body_length ** 2)

    if not 0 <= projection <= 1:
        return None

    signed_distance = (
        dx * hy - dy * hx
    ) / body_length

    # Preserve above/below meaning regardless
    # of which direction the person faces.
    if dx < 0:
        signed_distance = -signed_distance

    return signed_distance / body_length

def signed_angle(
    a: Point2D,
    b: Point2D,
    c: Point2D,
) -> float | None:

    ax = a[0] - b[0]
    ay = a[1] - b[1]

    cx = c[0] - b[0]
    cy = c[1] - b[1]

    if (
        math.hypot(ax, ay) < 1e-8
        or math.hypot(cx, cy) < 1e-8
    ):
        return None

    dot = ax * cx + ay * cy

    cross = ax * cy - ay * cx

    return math.degrees(
        math.atan2(cross, dot)
    )


def angular_difference(
    first: float,
    second: float,
) -> float:

    return abs(
        (first - second + 180) % 360 - 180
    )


def torso_tilt(
    shoulder: Point2D,
    hip: Point2D,
) -> float | None:

    vertical_reference = (
        hip[0],
        hip[1] - 1.0,
    )

    return signed_angle(
        vertical_reference,
        hip,
        shoulder,
    )
