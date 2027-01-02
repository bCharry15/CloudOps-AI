from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        GRANT SELECT (
            id,
            identity_issuer,
            identity_subject
        )
        ON TABLE users TO cloudops_app
        """
    )

    op.execute(
        """
        GRANT SELECT (
            organization_id,
            user_id,
            role_code
        )
        ON TABLE memberships TO cloudops_app
        """
    )


def downgrade() -> None:
    op.execute(
        """
        REVOKE SELECT (
            organization_id,
            user_id,
            role_code
        )
        ON TABLE memberships FROM cloudops_app
        """
    )

    op.execute(
        """
        REVOKE SELECT (
            id,
            identity_issuer,
            identity_subject
        )
        ON TABLE users FROM cloudops_app
        """
    )