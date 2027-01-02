
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    JSON,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class FormEvent(Base):
    __tablename__ = "form_events"

    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    set_id: Mapped[int] = mapped_column(
        ForeignKey("workout_sets.id"),
        index=True,
        nullable=False,
    )

    issue_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    metrics: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )

    event_key: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    workout_set = relationship(
        "WorkoutSet",
        back_populates="form_events",
    )

    __table_args__ = (
        UniqueConstraint(
            "event_key",
            name="uq_form_events_event_key",
        ),
    )
