from alembic import context

from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool

from carfor.db import database_url


def migrate():
    if context.is_offline_mode():
        context.configure(url=database_url(), literal_binds=True)
        with context.begin_transaction():
            context.run_migrations()
    else:
        with create_engine(database_url(), poolclass=NullPool).connect() as connection:
            context.configure(connection=connection)
            with context.begin_transaction():
                context.run_migrations()


migrate()
