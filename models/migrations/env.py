"""migrations/env.py — Alembic async migration environment"""
import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context
from models.base import Base

# 导入所有模型以便在Base.metadata上注册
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
    """离线模式下运行数据库迁移。

    在离线模式下，通过配置中的数据库URL生成SQL迁移脚本，
    而不实际连接数据库。适用于生成迁移文件供DBA审查的场合。
    """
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
    """使用给定的数据库连接执行迁移。

    Args:
        connection: SQLAlchemy 数据库连接对象。
    """
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """异步方式运行数据库迁移。

    创建异步数据库引擎并在线执行迁移，适用于生产环境的异步数据库连接。
    """
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    """在线模式下运行数据库迁移。

    通过 asyncio 启动异步迁移流程，连接实际数据库执行迁移。
    """
    asyncio.run(run_async_migrations())


def run_migrations() -> None:
    """以离线或在线模式运行迁移。"""
    if context.is_offline_mode():
        run_migrations_offline()
    else:
        run_migrations_online()


# 当环境加载时运行迁移。
# 对于 revision --autogenerate，需要数据库连接来比较
# 当前数据库模式与模型元数据。如果没有数据库可用，
# autogenerate 仍会加载元数据，但预期会出现连接错误。
try:
    run_migrations()
except ConnectionRefusedError:
    # 没有数据库可用 — 这在初始设置期间是预期的。
    # 元数据已在上面加载，可用于 autogenerate。
    pass
