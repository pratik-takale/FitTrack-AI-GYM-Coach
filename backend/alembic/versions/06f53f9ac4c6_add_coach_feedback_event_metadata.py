"""add coach feedback event metadata

Revision ID: 06f53f9ac4c6
Revises: cb0cdff33f5e
Create Date: 2027-01-02 10:35:34.272754

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '06f53f9ac4c6'
down_revision: Union[str, Sequence[str], None] = 'cb0cdff33f5e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    op.add_column(
        "coach_feedback",
        sa.Column(
            "event_id",
            sa.Uuid(),
            nullable=True,
        ),
    )

    op.add_column(
        "coach_feedback",
        sa.Column(
            "set_id",
            sa.Integer(),
            nullable=True,
        ),
    )

    op.add_column(
        "coach_feedback",
        sa.Column(
            "source",
            sa.String(length=16),
            nullable=True,
        ),
    )

    op.create_unique_constraint(
        "uq_coach_feedback_event_id",
        "coach_feedback",
        ["event_id"],
    )

    op.create_foreign_key(
        "fk_coach_feedback_set_id",
        "coach_feedback",
        "workout_sets",
        ["set_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.create_check_constraint(
        "ck_coach_feedback_source",
        "coach_feedback",
        "source IS NULL OR source IN ('llm', 'fallback')",
    )


def downgrade() -> None:

    op.drop_constraint(
        "ck_coach_feedback_source",
        "coach_feedback",
        type_="check",
    )

    op.drop_constraint(
        "fk_coach_feedback_set_id",
        "coach_feedback",
        type_="foreignkey",
    )

    op.drop_constraint(
        "uq_coach_feedback_event_id",
        "coach_feedback",
        type_="unique",
    )

    op.drop_column(
        "coach_feedback",
        "source",
    )

    op.drop_column(
        "coach_feedback",
        "set_id",
    )

    op.drop_column(
        "coach_feedback",
        "event_id",
    )