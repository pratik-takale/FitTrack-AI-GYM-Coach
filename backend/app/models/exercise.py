
from datetime import datetime

from sqlalchemy import String, Text, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Exercise(Base):
    __tablename__ = "exercises"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(100), unique=True, index=True
    )

    slug: Mapped[str] = mapped_column(
        String(100), unique=True
    )

    category: Mapped[str] = mapped_column(String(50))

    difficulty: Mapped[str] = mapped_column(String(30))

    description: Mapped[str | None] = mapped_column(Text)

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    workout_sets = relationship(
        "WorkoutSet", back_populates="exercise"
    )
