
from datetime import datetime

from sqlalchemy import (
    String, Text, ForeignKey,
    DateTime, JSON, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class FormEvent(Base):
    __tablename__ = "form_events"

    id: Mapped[int] = mapped_column(primary_key=True)

    set_id: Mapped[int] = mapped_column(
        ForeignKey("workout_sets.id"), index=True
    )

    issue_type: Mapped[str] = mapped_column(String(100))

    description: Mapped[str] = mapped_column(Text)

    metrics: Mapped[dict | None] = mapped_column(JSON)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    workout_set = relationship(
        "WorkoutSet", back_populates="form_events"
    )
