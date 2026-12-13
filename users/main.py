from fastapi import FastAPI
from api.v1.users import router as users_v1_router
from api.v2.users import router as users_v2_router

app = FastAPI(title="Users Service")
app.include_router(users_v1_router, prefix="/api/v1/users")
app.include_router(users_v2_router, prefix="/api/v2/users")


