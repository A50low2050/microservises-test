from httpx import AsyncClient


class TestOrdersService:
    """Тесты для Orders Service"""

    async def test_health_check(self, orders_client: AsyncClient) -> None:
        """Тест эндпоинта /health"""
        response = await orders_client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "orders_service is healthy"
