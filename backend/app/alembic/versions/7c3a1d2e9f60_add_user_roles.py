"""Add role-based access to users.

Revision ID: 7c3a1d2e9f60
Revises: fe56fa70289e
Create Date: 2026-12-02
"""

from alembic import op
import sqlalchemy as sa


revision = "7c3a1d2e9f60"
down_revision = "fe56fa70289e"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("user", sa.Column("role", sa.String(length=16), nullable=True))
    op.execute(
        'UPDATE "user" SET role = '
        "CASE WHEN is_superuser THEN 'admin' ELSE 'member' END"
    )

    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1 FROM "user"
                WHERE role IS NULL
                   OR role NOT IN ('admin', 'member')
                   OR role <> CASE WHEN is_superuser THEN 'admin' ELSE 'member' END
            ) THEN
                RAISE EXCEPTION 'User role backfill validation failed; refusing to remove legacy privileges';
            END IF;
        END $$;
        """
    )

    op.alter_column("user", "role", nullable=False, server_default="member")
    op.create_check_constraint(
        "user_role_allowed", "user", "role IN ('admin', 'manager', 'member')"
    )
    op.drop_column("user", "is_superuser")


def downgrade() -> None:
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM "user" WHERE role = 'manager') THEN
                RAISE EXCEPTION 'Cannot downgrade role migration while Manager users exist; the legacy is_superuser model cannot represent the Manager role';
            END IF;
        END $$;
        """
    )

    op.add_column("user", sa.Column("is_superuser", sa.Boolean(), nullable=True))
    op.execute(
        'UPDATE "user" SET is_superuser = (role = \'admin\') '
        "WHERE role IN ('admin', 'member')"
    )
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1 FROM "user"
                WHERE is_superuser IS NULL OR role NOT IN ('admin', 'member')
            ) THEN
                RAISE EXCEPTION 'Role downgrade validation failed; refusing data loss';
            END IF;
        END $$;
        """
    )

    op.alter_column("user", "is_superuser", nullable=False)
    op.drop_constraint("user_role_allowed", "user", type_="check")
    op.drop_column("user", "role")
