from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import APIRouter, FastAPI

from db.database import engine, init_db


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    await init_db()
    yield
    await engine.dispose()


app = FastAPI(title="Orders Service", lifespan=lifespan)
router = APIRouter()


@router.get("/health")
async def healthcheck() -> dict[str, Any]:
    return {"status": "orders_service is healthy"}


@router.get("/{order_id}")
async def get_order(order_id: int) -> dict[str, Any]:
    return {"order_id": order_id, "user_id": 1, "status": "delivered", "amount": 1500.0}


app.include_router(router, prefix="/api/v1/orders")
