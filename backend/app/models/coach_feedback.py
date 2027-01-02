
from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Uuid,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    func,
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
    event_id = Column(
    Uuid(as_uuid=True),
    nullable=True,
)

    set_id = Column(
    Integer,
    ForeignKey(
        "workout_sets.id",
        name="fk_coach_feedback_set_id",
        ondelete="SET NULL",
    ),
    nullable=True,
)

    source = Column(
    String(16),
    nullable=True,
)
__table_args__ = (
    UniqueConstraint(
        "event_id",
        name="uq_coach_feedback_event_id",
    ),
    CheckConstraint(
        "source IS NULL OR source IN ('llm', 'fallback')",
        name="ck_coach_feedback_source",
    ),
)