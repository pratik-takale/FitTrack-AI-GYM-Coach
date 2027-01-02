
from datetime import datetime

from sqlalchemy import (
    ForeignKey, DateTime, Float, func,
    CheckConstraint, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Column, String, DateTime, CheckConstraint
from app.db.base import Base


class WorkoutSet(Base):
    __tablename__ = "workout_sets"

    __table_args__ = (
        CheckConstraint("target_reps > 0"),
        CheckConstraint("completed_reps >= 0"),
        CheckConstraint("duration_seconds >= 0"),
        CheckConstraint("set_number > 0"),
        UniqueConstraint(
            "session_id",
            "exercise_id",
            "set_number",
            name="uq_workout_exercise_set"
        ),
        CheckConstraint(
    "status IN ('pending', 'active', 'completed', 'cancelled')",
    name="ck_workout_sets_status",
),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    session_id: Mapped[int] = mapped_column(
        ForeignKey("workout_sessions.id"), index=True
    )

    exercise_id: Mapped[int] = mapped_column(
        ForeignKey("exercises.id"), index=True
    )

    set_number: Mapped[int] = mapped_column()

    target_reps: Mapped[int] = mapped_column()

    completed_reps: Mapped[int] = mapped_column(default=0)

    duration_seconds: Mapped[float] = mapped_column(
        Float, default=0.0
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    session = relationship(
        "WorkoutSession", back_populates="workout_sets"
    )

    exercise = relationship(
        "Exercise", back_populates="workout_sets"
    )

    form_events = relationship(
        "FormEvent",
        back_populates="workout_set",
        cascade="all, delete-orphan"
    )
    status = Column(
    String(16),
    nullable=False,
    default="pending",
    server_default="pending",
)

    started_at = Column(
    DateTime(timezone=True),
    nullable=True,
)

    completed_at = Column(
    DateTime(timezone=True),
    nullable=True,
)