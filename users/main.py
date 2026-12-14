from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from db.database import engine, init_db
from users.api.v2.users import router as users_v2_router


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    await init_db()
    yield
    await engine.dispose()


app = FastAPI(title="Users Service", lifespan=lifespan)
app.include_router(users_v2_router, prefix="/api/v2/users")
