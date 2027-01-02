"""add workout set lifecycle fields

Revision ID: e8f02941694d
Revises: d6f53dbb0d7d
Create Date: 2027-01-01 21:51:11.032548

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e8f02941694d'
down_revision: Union[str, Sequence[str], None] = 'c3f953e354e3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:

    op.add_column(
        "workout_sets",
        sa.Column(
            "status",
            sa.String(length=16),
            server_default="pending",
            nullable=False,
        ),
    )

    op.add_column(
        "workout_sets",
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
    )

    op.add_column(
        "workout_sets",
        sa.Column(
            "completed_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
    )

    # Preserve existing workout progress.
    op.execute(
        """
        UPDATE workout_sets AS ws
        SET status = CASE
            WHEN ws.completed_reps >= ws.target_reps
                THEN 'completed'
            WHEN session.status IN ('completed', 'cancelled')
                THEN 'cancelled'
            WHEN ws.completed_reps > 0
                THEN 'active'
            ELSE 'pending'
        END
        FROM workout_sessions AS session
        WHERE ws.session_id = session.id
        """
    )

    op.create_check_constraint(
        "ck_workout_sets_status",
        "workout_sets",
        "status IN ('pending', 'active', 'completed', 'cancelled')",
    )


def downgrade() -> None:

    op.drop_constraint(
        "ck_workout_sets_status",
        "workout_sets",
        type_="check",
    )

    op.drop_column(
        "workout_sets",
        "completed_at",
    )

    op.drop_column(
        "workout_sets",
        "started_at",
    )

    op.drop_column(
        "workout_sets",
        "status",
    )