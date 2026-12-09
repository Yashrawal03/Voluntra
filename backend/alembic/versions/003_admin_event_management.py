"""add_event_featured_deleted_extend_audit_logs

Revision ID: 003_admin_event_management
Revises: 002_admin_user_management
Create Date: 2026-07-27 07:34:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "003_admin_event_management"
down_revision: str | None = "002_admin_user_management"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # ── events: add is_featured and deleted_at ────────────────────────────
    op.add_column(
        "events",
        sa.Column(
            "is_featured",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
    )
    op.add_column(
        "events",
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
    )

    # ── audit_logs: make target_user_id nullable, add target_event_id ─────
    with op.batch_alter_table("audit_logs", schema=None) as batch_op:
        batch_op.alter_column("target_user_id", existing_type=sa.String(36), nullable=True)
        batch_op.add_column(sa.Column("target_event_id", sa.String(length=36), nullable=True))
        batch_op.create_foreign_key(
            "fk_audit_logs_target_event_id",
            "events",
            ["target_event_id"],
            ["id"],
            ondelete="SET NULL",
        )
        batch_op.create_index(
            op.f("ix_audit_logs_target_event_id"),
            ["target_event_id"],
            unique=False,
        )


def downgrade() -> None:
    with op.batch_alter_table("audit_logs", schema=None) as batch_op:
        batch_op.drop_index(op.f("ix_audit_logs_target_event_id"))
        batch_op.drop_constraint("fk_audit_logs_target_event_id", type_="foreignkey")
        batch_op.drop_column("target_event_id")
        batch_op.alter_column("target_user_id", existing_type=sa.String(36), nullable=False)
    op.drop_column("events", "deleted_at")
    op.drop_column("events", "is_featured")
