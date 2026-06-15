"""reminders.mention_username, mention_source

Revision ID: 20260615_0007
Revises: 20260604_0006
Create Date: 2026-06-15

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20260615_0007"
down_revision: Union[str, None] = "20260604_0006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("reminders", sa.Column("mention_username", sa.String(64), nullable=True))
    op.add_column("reminders", sa.Column("mention_source", sa.String(16), nullable=True))


def downgrade() -> None:
    op.drop_column("reminders", "mention_source")
    op.drop_column("reminders", "mention_username")
