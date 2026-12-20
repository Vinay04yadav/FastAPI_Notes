import os
import sys
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from dotenv import load_dotenv
from sqlalchemy import engine_from_config, pool
from sqlalchemy.engine import URL

# Alembic executes this file from TodoApp/todoalembic. Add TodoApp to sys.path
# so the application's models.py and database.py modules can be imported.
todo_app_dir = Path(__file__).resolve().parents[1]
project_root = todo_app_dir.parent
sys.path.insert(0, str(todo_app_dir))

# Load secrets/configuration from the repository-root .env file.
load_dotenv(project_root / ".env")

import models

# Alembic configuration from alembic.ini.
config = context.config

# Configure logging if a config file was supplied.
fileConfig(config.config_file_name)

# Autogenerate migrations from the application's SQLAlchemy metadata.
target_metadata = models.Base.metadata

# Build the PostgreSQL URL from environment variables instead of storing real
# credentials in alembic.ini.
database_url = URL.create(
    "postgresql+psycopg2",
    username="postgres",
    password=os.environ["POSTGRES_PASSWORD"],
    host=os.getenv("POSTGRES_HOST", "localhost"),
    port=int(os.getenv("POSTGRES_PORT", "5432")),
    database=os.environ["POSTGRES_DATABASE"],
)

# alembic.ini is parsed with ConfigParser, which uses % for interpolation.
# Escape percent signs here; ConfigParser restores the URL when it is read.
config.set_main_option(
    "sqlalchemy.url",
    database_url.render_as_string(hide_password=False).replace("%", "%%"),
)


def run_migrations_offline() -> None:
    """Run migrations without a live database connection."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations using a PostgreSQL engine."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
