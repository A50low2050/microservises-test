from uuid import UUID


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
