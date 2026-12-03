"""Add event status and capacity.

Revision ID: c42fd13a8e90
Revises: a567cb925753
Create Date: 2026-12-03
"""
from alembic import op
import sqlalchemy as sa


revision = "c42fd13a8e90"
down_revision = "a567cb925753"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "events",
        sa.Column("status", sa.String(length=20), server_default="published", nullable=False),
    )
    op.add_column("events", sa.Column("capacity", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("events", "capacity")
    op.drop_column("events", "status")
