from typing import Any, cast
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import User


class UserRepository:
    """Репозиторий пользователей в БД."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        *,
        name: str,
        email: str,
        is_active: bool = True,
    ) -> User:
        user = User(name=name, email=email, is_active=is_active)
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def get_by_id(self, user_id: UUID) -> User | None:
        result = await self.session.get(User, user_id)
        return cast(User | None, result)

    async def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email.lower())
        result = await self.session.execute(statement)
        return cast(User | None, result.scalar_one_or_none())

    async def get_all(self) -> list[User]:
        statement = select(User).order_by(User.created_at)
        result = await self.session.execute(statement)
        return list(result.scalars().all())

    async def update(self, user: User, data: dict[str, Any]) -> User:
        for field, value in data.items():
            setattr(user, field, value)
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def delete(self, user: User) -> None:
        await self.session.delete(user)
        await self.session.flush()
