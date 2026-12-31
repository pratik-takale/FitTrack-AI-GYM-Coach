
from datetime import datetime

from sqlalchemy import (
    String, ForeignKey, DateTime,
    CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class WorkoutSession(Base):
    __tablename__ = "workout_sessions"

    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'completed', 'cancelled')",
            name="ck_workout_session_status"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), index=True
    )

    status: Mapped[str] = mapped_column(
        String(20), default="active"
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    user = relationship(
        "User", back_populates="workout_sessions"
    )

    workout_sets = relationship(
        "WorkoutSet",
        back_populates="session",
        cascade="all, delete-orphan"
    )

    coach_feedback = relationship(
        "CoachFeedback",
        back_populates="session",
        cascade="all, delete-orphan"
    )
