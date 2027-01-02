from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        GRANT INSERT (
            identity_issuer,
            identity_subject,
            email,
            display_name
        )
        ON TABLE users TO cloudops_app
        """
    )


def downgrade() -> None:
    op.execute(
        """
        REVOKE INSERT (
            identity_issuer,
            identity_subject,
            email,
            display_name
        )
        ON TABLE users FROM cloudops_app
        """
    )