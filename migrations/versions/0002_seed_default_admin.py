"""seed the default administrator"""

import os
from datetime import UTC, datetime
from uuid import uuid4

import sqlalchemy as sa
from alembic import op

from app.core.security import hash_password

revision = "0002_seed_default_admin"
down_revision = "0001_create_users"
branch_labels = None
depends_on = None

DEFAULT_EMAIL = "admin@example.com"
DEFAULT_FULL_NAME = "Administrator"
DEFAULT_PASSWORD = "change-me-now-please"


def upgrade() -> None:
    email = os.getenv("DEFAULT_ADMIN_EMAIL", DEFAULT_EMAIL).strip().lower()
    full_name = os.getenv("DEFAULT_ADMIN_FULL_NAME", DEFAULT_FULL_NAME).strip()
    password = os.getenv("DEFAULT_ADMIN_PASSWORD", DEFAULT_PASSWORD)
    now = datetime.now(UTC)
    op.get_bind().execute(
        sa.table(
            "users",
            sa.column("id", sa.Uuid()),
            sa.column("email", sa.String()),
            sa.column("full_name", sa.String()),
            sa.column("hashed_password", sa.String()),
            sa.column("role", sa.String()),
            sa.column("is_active", sa.Boolean()),
            sa.column("created_at", sa.DateTime(timezone=True)),
            sa.column("updated_at", sa.DateTime(timezone=True)),
        )
        .insert()
        .values(
            id=uuid4(),
            email=email,
            full_name=full_name,
            hashed_password=hash_password(password),
            role="admin",
            is_active=True,
            created_at=now,
            updated_at=now,
        )
    )


def downgrade() -> None:
    email = os.getenv("DEFAULT_ADMIN_EMAIL", DEFAULT_EMAIL).strip().lower()
    op.execute(sa.text("DELETE FROM users WHERE email = :email").bindparams(email=email))
