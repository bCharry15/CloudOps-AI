from sqlalchemy import URL, create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

from cloudops.config import Settings


class Database:
    def __init__(self, settings: Settings) -> None:
        self.engine: Engine | None = None

        if settings.db_password is None:
            return

        database_url = URL.create(
            drivername="postgresql+psycopg",
            username=settings.db_user,
            password=settings.db_password.get_secret_value(),
            host=settings.db_host,
            port=settings.db_port,
            database=settings.db_name,
        )

        self.engine = create_engine(
            database_url,
            pool_pre_ping=True,
            pool_timeout=3,
            connect_args={"connect_timeout": 3},
        )

    def ping(self) -> bool:
        if self.engine is None:
            return False

        try:
            with self.engine.connect() as connection:
                result = connection.execute(text("SELECT 1")).scalar_one()

                return result == 1

        except SQLAlchemyError:
            return False

    def dispose(self) -> None:
        if self.engine is not None:
            self.engine.dispose()
