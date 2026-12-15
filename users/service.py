from uuid import UUID

from db.models import User
from users.repo import UserRepository
from users.schemas.user import UserCreate, UserUpdate


class UserServiceError(Exception):
    """Базовая ошибка сервиса пользователей."""


class UserNotFoundError(UserServiceError):
    """Пользователь не найден."""

    def __init__(self, user_id: UUID) -> None:
        super().__init__(f"Пользователь id={user_id} отсутствует")


class EmailAlreadyExistsError(UserServiceError):
    """Email уже существует."""

    def __init__(self, email: str) -> None:
        super().__init__(f"Такой email уже используется: {email}")


class UserService:
    """Бизнес-логика пользователей: валидация и обработка ошибок."""

    def __init__(self, repository: UserRepository) -> None:
        self.repository = repository

    async def create_user(self, data: UserCreate) -> User:
        existing_user = await self.repository.get_by_email(data.email)
        if existing_user is not None:
            raise EmailAlreadyExistsError(data.email)
        return await self.repository.create(
            name=data.name,
            email=data.email,
            is_active=data.is_active,
        )

    async def get_user(self, user_id: UUID) -> User:
        user = await self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError(user_id)
        return user

    async def get_users(self) -> list[User]:
        return await self.repository.get_all()

    async def update_user(self, user_id: UUID, data: UserUpdate) -> User:
        user = await self.get_user(user_id)
        changes = data.model_dump(exclude_unset=True)

        new_email = changes.get("email")
        if new_email is not None and new_email != user.email.lower():
            existing_user = await self.repository.get_by_email(new_email)
            if existing_user is not None and existing_user.id != user.id:
                raise EmailAlreadyExistsError(new_email)

        return await self.repository.update(user, changes)

    async def delete_user(self, user_id: UUID) -> None:
        user = await self.get_user(user_id)
        await self.repository.delete(user)
