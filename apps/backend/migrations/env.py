from alembic import context

from cloudops.config import Settings
from cloudops.database import Database
from cloudops.models import Base

target_metadata = Base.metadata

settings = Settings()
database = Database(settings)

if database.engine is None:
    raise RuntimeError(
        "Database credentials are required to run migrations."
    )


def run_migrations_offline() -> None:
    context.configure(
        url=database.engine.url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    with database.engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


try:
    if context.is_offline_mode():
        run_migrations_offline()
    else:
        run_migrations_online()

finally:
    database.dispose()