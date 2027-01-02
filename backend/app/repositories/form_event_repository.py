import hashlib

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.form_event import FormEvent
from app.schemas.detection import FormIssueEvent


FORM_ISSUE_DESCRIPTIONS = {
    "HIP_BELOW_BODY_LINE": (
        "Hips detected below the estimated body line"
    ),
    "HIP_ABOVE_BODY_LINE": (
        "Hips detected above the estimated body line"
    ),
    "UPPER_ARM_DRIFT": (
        "Upper arm movement detected"
    ),
    "TORSO_TILT_CHANGE": (
        "Change in torso tilt detected"
    ),
}


def build_event_key(
    stream_token: str,
    set_id: int,
    event: FormIssueEvent,
) -> str:

    raw_key = (
        f"{stream_token}:"
        f"{set_id}:"
        f"{event.code}:"
        f"{event.timestamp_ms}"
    )

    return hashlib.sha256(
        raw_key.encode("utf-8")
    ).hexdigest()


def save_form_events(
    db: Session,
    set_id: int,
    stream_token: str,
    events: list[FormIssueEvent],
    metrics: dict | None = None,
) -> int:

    saved_count = 0

    seen_keys = set()

    for event in events:

        event_key = build_event_key(
            stream_token=stream_token,
            set_id=set_id,
            event=event,
        )

        if event_key in seen_keys:
            continue

        seen_keys.add(event_key)

        existing = db.scalar(
            select(FormEvent.id).where(
                FormEvent.event_key == event_key
            )
        )

        if existing is not None:
            continue

        form_event = FormEvent(
            set_id=set_id,
            event_key=event_key,
            issue_type=event.code,
            description=FORM_ISSUE_DESCRIPTIONS.get(
                event.code,
                "Confirmed exercise form issue",
            ),
            metrics={
                "timestamp_ms": event.timestamp_ms,
                "duration_ms": event.duration_ms,
                "detection_metrics": metrics or {},
            },
        )

        db.add(form_event)

        saved_count += 1

    return saved_count