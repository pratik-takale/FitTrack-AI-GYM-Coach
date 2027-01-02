"""add workout stream ownership token

Revision ID: def18ed8485f
Revises: e8f02941694d
Create Date: 2027-01-01 23:31:41.789896

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'def18ed8485f'
down_revision: Union[str, Sequence[str], None] = 'e8f02941694d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    op.add_column(
        "workout_sessions",
        sa.Column(
            "stream_token",
            sa.String(length=36),
            nullable=True,
        ),
    )


def downgrade() -> None:

    op.drop_column(
        "workout_sessions",
        "stream_token",
    )