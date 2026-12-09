"""Add volunteer_card_id column to users table.

Revision ID: 005_volunteer_card_id
Revises: 464eff1b1ec5_add_notifications_table
Create Date: 2026-07-27
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "005_volunteer_card_id"
down_revision: Union[str, None] = "004_admin_organizer_management"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("users", sa.Column("volunteer_card_id", sa.String(length=50), nullable=True))
    op.create_index(op.f("ix_users_volunteer_card_id"), "users", ["volunteer_card_id"], unique=True)


def downgrade() -> None:
    op.drop_index(op.f("ix_users_volunteer_card_id"), table_name="users")
    op.drop_column("users", "volunteer_card_id")
