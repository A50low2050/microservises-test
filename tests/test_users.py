from collections.abc import AsyncGenerator
from datetime import UTC, datetime
from typing import Any, cast
from uuid import UUID, uuid4

import pytest
from faker import Faker
from httpx import ASGITransport, AsyncClient

from db.models import User
from users.api.depends import get_user_service
from users.main import app as users_app
from users.repo import UserRepository
from users.schemas.user import UserCreate
from users.service import UserService

API_PREFIX = "/api/v2/users"


class FakeUserRepository:
    """In-memory репозиторий для модульных тестов."""

    def __init__(self) -> None:
        self.users: dict[UUID, User] = {}

    async def create(
        self,
        *,
        name: str,
        email: str,
        is_active: bool = True,
    ) -> User:
        user = User(
            id=uuid4(),
            name=name,
            email=email,
            is_active=is_active,
            created_at=datetime.now(UTC),
        )
        self.users[user.id] = user
        return user

    async def get_by_id(self, user_id: UUID) -> User | None:
        return self.users.get(user_id)

    async def get_by_email(self, email: str) -> User | None:
        normalized_email = email.lower()
        for user in self.users.values():
            if user.email.lower() == normalized_email:
                return user
        return None

    async def get_all(self) -> list[User]:
        return list(self.users.values())

    async def update(self, user: User, data: dict[str, Any]) -> User:
        for field, value in data.items():
            setattr(user, field, value)
        return user

    async def delete(self, user: User) -> None:
        self.users.pop(user.id, None)


@pytest.fixture
def fake_repo() -> FakeUserRepository:
    return FakeUserRepository()


@pytest.fixture
def user_service(fake_repo: FakeUserRepository) -> UserService:
    return UserService(cast(UserRepository, fake_repo))


@pytest.fixture
def faker() -> Faker:
    return Faker()


@pytest.fixture
async def users_api_client(
    user_service: UserService,
) -> AsyncGenerator[AsyncClient, None]:
    users_app.dependency_overrides[get_user_service] = lambda: user_service
    transport = ASGITransport(app=users_app)
    try:
        async with AsyncClient(
            transport=transport,
            base_url=f"http://test{API_PREFIX}",
        ) as client:
            yield client
    finally:
        users_app.dependency_overrides.clear()


async def create_user(client: AsyncClient, faker: Faker) -> dict[str, Any]:
    response = await client.post(
        "/",
        json={"name": faker.name(), "email": faker.email()},
    )
    assert response.status_code == 201
    return cast(dict[str, Any], response.json())


class TestUserSchemas:
    """Модульные тесты схем пользователей."""

    def test_email_normalization(self, faker: Faker) -> None:
        raw_email = faker.email().upper()

        user = UserCreate(name=faker.name(), email=raw_email)

        assert user.email == raw_email.lower()


class TestUsersService:
    """Тесты Users Service через API."""

    async def test_health_check(self, users_api_client: AsyncClient) -> None:
        response = await users_api_client.get("/health")

        assert response.status_code == 200
        assert response.json()["status"] == "users_service is healthy"

    async def test_create_user(
        self,
        users_api_client: AsyncClient,
        faker: Faker,
        fake_repo: FakeUserRepository,
    ) -> None:
        payload = {"name": faker.name(), "email": faker.email()}

        response = await users_api_client.post("/", json=payload)

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == payload["name"]
        assert data["email"] == payload["email"].lower()
        assert data["is_active"] is True
        assert UUID(data["id"]) in fake_repo.users

    async def test_create_user_with_duplicate_email(
        self,
        users_api_client: AsyncClient,
        faker: Faker,
        fake_repo: FakeUserRepository,
    ) -> None:
        email = faker.email()
        first_response = await users_api_client.post(
            "/",
            json={"name": faker.name(), "email": email},
        )
        second_response = await users_api_client.post(
            "/",
            json={"name": faker.name(), "email": email.upper()},
        )

        assert first_response.status_code == 201
        assert second_response.status_code == 409
        assert "email" in second_response.json()["detail"]
        assert len(fake_repo.users) == 1

    async def test_get_users(
        self,
        users_api_client: AsyncClient,
        faker: Faker,
    ) -> None:
        await create_user(users_api_client, faker)
        await create_user(users_api_client, faker)

        response = await users_api_client.get("/")

        assert response.status_code == 200
        assert len(response.json()) == 2

    async def test_get_user_not_found(self, users_api_client: AsyncClient) -> None:
        user_id = uuid4()

        response = await users_api_client.get(f"/{user_id}")

        assert response.status_code == 404
        assert str(user_id) in response.json()["detail"]

    async def test_update_user(
        self,
        users_api_client: AsyncClient,
        faker: Faker,
    ) -> None:
        created_user = await create_user(users_api_client, faker)
        new_name = faker.name()
        new_email = faker.email()

        response = await users_api_client.patch(
            f"/{created_user['id']}",
            json={"name": new_name, "email": new_email},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == created_user["id"]
        assert data["name"] == new_name
        assert data["email"] == new_email.lower()

    async def test_update_user_not_found(self, users_api_client: AsyncClient) -> None:
        response = await users_api_client.patch(
            f"/{uuid4()}",
            json={"name": "Новое имя"},
        )

        assert response.status_code == 404

    async def test_update_user_with_duplicate_email(
        self,
        users_api_client: AsyncClient,
        faker: Faker,
    ) -> None:
        first_user = await create_user(users_api_client, faker)
        second_user = await create_user(users_api_client, faker)

        response = await users_api_client.patch(
            f"/{second_user['id']}",
            json={"email": first_user["email"]},
        )

        assert response.status_code == 409

    async def test_delete_user(
        self,
        users_api_client: AsyncClient,
        faker: Faker,
        fake_repo: FakeUserRepository,
    ) -> None:
        created_user = await create_user(users_api_client, faker)

        response = await users_api_client.delete(f"/{created_user['id']}")

        assert response.status_code == 200
        assert response.json()["message"] == "Пользователь успешно удалён"
        assert UUID(created_user["id"]) not in fake_repo.users
        get_response = await users_api_client.get(f"/{created_user['id']}")
        assert get_response.status_code == 404

    async def test_delete_user_not_found(self, users_api_client: AsyncClient) -> None:
        response = await users_api_client.delete(f"/{uuid4()}")

        assert response.status_code == 404

    async def test_create_user_validation_error(
        self,
        users_api_client: AsyncClient,
    ) -> None:
        response = await users_api_client.post(
            "/",
            json={"name": "   ", "email": "not-an-email"},
        )

        assert response.status_code == 422
        detail = response.json()["detail"]
        assert isinstance(detail, str)
        assert "name" in detail
        assert "email" in detail
        assert "невалидный email" in detail

    async def test_create_user_missing_required_field(
        self,
        users_api_client: AsyncClient,
        faker: Faker,
    ) -> None:
        response = await users_api_client.post(
            "/",
            json={"name": faker.name()},
        )

        assert response.status_code == 422
        detail = response.json()["detail"]
        assert isinstance(detail, str)
        assert "email" in detail
        assert "обязательно" in detail

    async def test_create_user_invalid_email(
        self,
        users_api_client: AsyncClient,
        faker: Faker,
    ) -> None:
        response = await users_api_client.post(
            "/",
            json={"name": faker.name(), "email": "not-an-email"},
        )

        assert response.status_code == 422
        detail = response.json()["detail"]
        assert isinstance(detail, str)
        assert "email" in detail
        assert "невалидный email" in detail

    async def test_put_method_not_allowed(
        self,
        users_api_client: AsyncClient,
        faker: Faker,
    ) -> None:
        created_user = await create_user(users_api_client, faker)

        response = await users_api_client.put(
            f"/{created_user['id']}",
            json={"name": faker.name()},
        )

        assert response.status_code == 405
