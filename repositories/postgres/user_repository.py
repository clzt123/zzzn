"""repositories/postgres/user_repository.py"""
from sqlalchemy.ext.asyncio import AsyncSession
from repositories.base import BaseRepository
from models.user import User


class UserRepository(BaseRepository[User]):
    def __init__(self, session: AsyncSession, factory_id: str):
        super().__init__(session, factory_id, User)

    async def find_by_username(self, username: str) -> User | None:
        result = await self.session.execute(
            self._where(User.username == username)
        )
        return result.scalar_one_or_none()

    async def find_active_users(self, limit: int = 100) -> list[User]:
        result = await self.session.execute(
            self._where(User.is_active == True).limit(limit)
        )
        return list(result.scalars().all())
