from __future__ import annotations

import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.models import Base

# Це об'єкт конфігурації Alembic, який дає доступ до значень з `alembic.ini`.
config = context.config

# Налаштування логування через `alembic.ini`.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Метадані моделей, потрібні для `--autogenerate`.
target_metadata = Base.metadata


def _get_database_url() -> str:
    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError(
            "DATABASE_URL is not set for Alembic.\n"
            'Example: export DATABASE_URL="postgresql+psycopg://postgres:password@localhost:5432/postgres"'
        )
    return url


def run_migrations_offline() -> None:
    """Запуск міграцій в 'offline' режимі (генерує SQL без підключення до БД)."""
    url = _get_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Запуск міграцій в 'online' режимі (застосовує міграції напряму до БД)."""
    configuration = config.get_section(config.config_ini_section, {})
    configuration["sqlalchemy.url"] = _get_database_url()

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

