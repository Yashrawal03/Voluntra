"""make applications.role_id nullable

Revision ID: 006_make_role_id_nullable
Revises: 005_volunteer_card_id
Create Date: 2026-09-21 13:00:00.000000

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "006_make_role_id_nullable"
down_revision: str | None = "005_volunteer_card_id"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # SQLite does not support ALTER COLUMN directly; use batch mode
    with op.batch_alter_table("applications") as batch_op:
        batch_op.alter_column(
            "role_id",
            existing_type=sa.String(length=36),
            nullable=True,
        )


def downgrade() -> None:
    with op.batch_alter_table("applications") as batch_op:
        batch_op.alter_column(
            "role_id",
            existing_type=sa.String(length=36),
            nullable=False,
        )
