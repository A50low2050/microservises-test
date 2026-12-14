from httpx import AsyncClient


class TestUsersService:
    """Тесты для Users Service"""

    async def test_health_check(self, users_client: AsyncClient) -> None:
        """Тест эндпоинта /health"""
        response = await users_client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "users_service is healthy"
