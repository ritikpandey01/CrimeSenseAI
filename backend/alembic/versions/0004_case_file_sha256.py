"""Add SHA-256 file_hash to case_files for tamper-evident evidence integrity

Revision ID: 0004_case_file_sha256
Revises: 0003_advanced_modules
Create Date: 2026-12-28
"""
from typing import Sequence, Union
import sqlalchemy as sa
from alembic import op

revision: str = "0004_case_file_sha256"
down_revision: Union[str, None] = "0003_advanced_modules"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    if insp.has_table("case_files"):
        cols = [c["name"] for c in insp.get_columns("case_files")]
        if "file_hash" not in cols:
            op.add_column("case_files", sa.Column("file_hash", sa.String(128), nullable=True))


def downgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    if insp.has_table("case_files"):
        cols = [c["name"] for c in insp.get_columns("case_files")]
        if "file_hash" in cols:
            op.drop_column("case_files", "file_hash")
