from api.v2.users import router as users_v2_router
from fastapi import FastAPI

app = FastAPI(title="Users Service")
app.include_router(users_v2_router, prefix="/api/v2/users")
