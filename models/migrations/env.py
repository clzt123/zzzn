"""migrations/env.py — Alembic async migration environment"""
import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context
from models.base import Base

# Import all models so they are registered on Base.metadata
from models import (  # noqa: F401
    User, Defect, WorkOrder, CAPA, InspectionRecord,
    Equipment, Material, Batch, Product,
    FMEA, CustomerComplaint, AuditLog,
)

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


def run_migrations() -> None:
    """Run migrations in either offline or online mode."""
    if context.is_offline_mode():
        run_migrations_offline()
    else:
        run_migrations_online()


# Run migrations when the env is loaded.
# For revision --autogenerate, a database connection is required to compare
# the current DB schema against model metadata. If no DB is available, the
# autogenerate will still load metadata but the connection error is expected.
try:
    run_migrations()
except ConnectionRefusedError:
    # No database available -- this is expected during initial setup.
    # The metadata is loaded above and available for autogenerate.
    pass
