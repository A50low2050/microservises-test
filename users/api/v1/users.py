from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
async def health_check():
    return {"status": "healthy", "service": "users"}


@router.get("/{user_id}")
async def get_user(user_id: int):
    return {"service": "users", "user_id": user_id, "name": "Ivan"}

@router.get("/")
async def get_users():
    return {"service": "users", "data": ["user1", "user2"]}