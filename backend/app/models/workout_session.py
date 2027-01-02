
from datetime import datetime

from sqlalchemy import (
    String,
    ForeignKey,
    DateTime,
    CheckConstraint,
    func,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from app.db.base import Base
from sqlalchemy import Column, String

class WorkoutSession(Base):
    __tablename__ = "workout_sessions"

    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'completed', 'cancelled')",
            name="ck_workout_session_status",
        ),
    )

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    # User Foreign Key
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        index=True,
        nullable=False,
    )

    # Workout Status
    status: Mapped[str] = mapped_column(
        String(20),
        default="active",
        server_default="active",
        nullable=False,
    )

    # Workout Start Time
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Workout Completion Time
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # User Relationship
    user: Mapped["User"] = relationship(
        "User",
        back_populates="workout_sessions",
    )

    # Workout Sets Relationship
    workout_sets: Mapped[list["WorkoutSet"]] = relationship(
        "WorkoutSet",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="WorkoutSet.set_number",
    )

    # Coach Feedback Relationship
    coach_feedback: Mapped[list["CoachFeedback"]] = relationship(
        "CoachFeedback",
        back_populates="session",
        cascade="all, delete-orphan",
    )
    stream_token = Column(
    String(36),
    nullable=True,
)