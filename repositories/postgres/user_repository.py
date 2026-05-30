"""repositories/postgres/user_repository.py — 用户数据仓储。

提供用户数据的查询操作。
"""

from sqlalchemy.ext.asyncio import AsyncSession
from repositories.base import BaseRepository
from models.user import User


class UserRepository(BaseRepository[User]):
    """用户数据仓储，封装 User 模型的数据访问操作。

    继承自 BaseRepository，自动应用 factory_id 过滤。
    """

    def __init__(self, session: AsyncSession, factory_id: str):
        """初始化用户仓储。

        Args:
            session: SQLAlchemy 异步会话。
            factory_id: 工厂标识（多租户隔离）。
        """
        super().__init__(session, factory_id, User)

    async def find_by_username(self, username: str) -> User | None:
        """按用户名查询用户。

        Args:
            username: 用户名。

        Returns:
            匹配的用户对象，未找到时返回 None。
        """
        result = await self.session.execute(
            self._where(User.username == username)
        )
        return result.scalar_one_or_none()

    async def find_active_users(self, limit: int = 100) -> list[User]:
        """查询所有激活状态的用户。

        Args:
            limit: 最多返回条数，默认100。

        Returns:
            激活用户对象列表。
        """
        result = await self.session.execute(
            self._where(User.is_active == True).limit(limit)
        )
        return list(result.scalars().all())
