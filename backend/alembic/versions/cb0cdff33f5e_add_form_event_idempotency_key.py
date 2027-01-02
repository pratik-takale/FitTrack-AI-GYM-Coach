"""add form event idempotency key

Revision ID: cb0cdff33f5e
Revises: def18ed8485f
Create Date: 2027-01-02 00:46:34.307793

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'cb0cdff33f5e'
down_revision: Union[str, Sequence[str], None] = 'def18ed8485f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    op.add_column(
        "form_events",
        sa.Column(
            "event_key",
            sa.String(length=64),
            nullable=True,
        ),
    )

    op.create_unique_constraint(
        "uq_form_events_event_key",
        "form_events",
        ["event_key"],
    )


def downgrade() -> None:

    op.drop_constraint(
        "uq_form_events_event_key",
        "form_events",
        type_="unique",
    )

    op.drop_column(
        "form_events",
        "event_key",
    )