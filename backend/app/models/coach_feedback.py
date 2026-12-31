
from datetime import datetime

from sqlalchemy import (
    String, Text, ForeignKey,
    DateTime, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class CoachFeedback(Base):
    __tablename__ = "coach_feedback"

    id: Mapped[int] = mapped_column(primary_key=True)

    session_id: Mapped[int] = mapped_column(
        ForeignKey("workout_sessions.id"), index=True
    )

    event: Mapped[str] = mapped_column(String(100))

    feedback: Mapped[str] = mapped_column(Text)

    model_name: Mapped[str | None] = mapped_column(
        String(100)
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    session = relationship(
        "WorkoutSession", back_populates="coach_feedback"
    )
