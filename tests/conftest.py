from collections.abc import AsyncGenerator

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from orders.main import app as orders_app
from users.main import app as users_app

USERS_API_PREFIX = "/api/v2/users"
ORDERS_API_PREFIX = "/api/v1/orders"


@pytest.fixture
def users_app_instance() -> FastAPI:
    return users_app


@pytest.fixture
def orders_app_instance() -> FastAPI:
    return orders_app


@pytest.fixture
async def users_client(users_app_instance: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    transport = ASGITransport(app=users_app_instance)
    async with AsyncClient(
        transport=transport, base_url=f"http://test{USERS_API_PREFIX}"
    ) as client:
        yield client


@pytest.fixture
async def orders_client(orders_app_instance: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    transport = ASGITransport(app=orders_app_instance)
    async with AsyncClient(
        transport=transport, base_url=f"http://test{ORDERS_API_PREFIX}"
    ) as client:
        yield client
