import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "CREATE EXTENSION IF NOT EXISTS vector"
    )

    op.create_table(
        "organizations",
        sa.Column(
            "id",
            sa.Uuid(),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("slug", sa.String(100), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "slug",
            name="uq_organizations_slug",
        ),
    )

    op.create_table(
        "users",
        sa.Column(
            "id",
            sa.Uuid(),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "identity_issuer",
            sa.String(500),
            nullable=False,
        ),
        sa.Column(
            "identity_subject",
            sa.String(255),
            nullable=False,
        ),
        sa.Column("email", sa.String(320), nullable=False),
        sa.Column(
            "display_name",
            sa.String(200),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "identity_issuer",
            "identity_subject",
            name="uq_users_external_identity",
        ),
    )

    op.create_table(
        "roles",
        sa.Column(
            "code",
            sa.String(50),
            primary_key=True,
        ),
        sa.Column("name", sa.String(100), nullable=False),
    )

    op.create_table(
        "memberships",
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey(
                "organizations.id",
                ondelete="CASCADE",
            ),
            primary_key=True,
        ),
        sa.Column(
            "user_id",
            sa.Uuid(),
            sa.ForeignKey(
                "users.id",
                ondelete="CASCADE",
            ),
            primary_key=True,
        ),
        sa.Column(
            "role_code",
            sa.String(50),
            sa.ForeignKey("roles.code"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )

    op.create_index(
        "ix_memberships_user_id",
        "memberships",
        ["user_id"],
    )

    roles_table = sa.table(
        "roles",
        sa.column("code", sa.String),
        sa.column("name", sa.String),
    )

    op.bulk_insert(
        roles_table,
        [
            {
                "code": "organization_admin",
                "name": "Organization Admin",
            },
            {
                "code": "devops_engineer",
                "name": "DevOps Engineer",
            },
            {
                "code": "security_analyst",
                "name": "Security Analyst",
            },
            {
                "code": "viewer",
                "name": "Viewer",
            },
        ],
    )

    op.execute(
        "GRANT SELECT ON TABLE roles TO cloudops_app"
    )


def downgrade() -> None:
    op.drop_index(
        "ix_memberships_user_id",
        table_name="memberships",
    )

    op.drop_table("memberships")
    op.drop_table("roles")
    op.drop_table("users")
    op.drop_table("organizations")