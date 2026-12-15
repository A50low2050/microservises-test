from uuid import UUID

from fastapi import APIRouter, status

from db.models import User
from users.api.depends import UserServiceDep
from users.schemas.user import UserCreate, UserDeleteResponse, UserRead, UserUpdate

router = APIRouter(tags=["users"])


@router.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "users_service is healthy"}


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(payload: UserCreate, service: UserServiceDep) -> User:
    return await service.create_user(payload)


@router.get("/", response_model=list[UserRead])
async def get_users(service: UserServiceDep) -> list[User]:
    return await service.get_users()


@router.get("/{user_id}", response_model=UserRead)
async def get_user(user_id: UUID, service: UserServiceDep) -> User:
    return await service.get_user(user_id)


@router.patch("/{user_id}", response_model=UserRead)
async def update_user(user_id: UUID, payload: UserUpdate, service: UserServiceDep) -> User:
    return await service.update_user(user_id, payload)


@router.delete(
    "/{user_id}",
    response_model=UserDeleteResponse,
    status_code=status.HTTP_200_OK,
)
async def delete_user(user_id: UUID, service: UserServiceDep) -> UserDeleteResponse:
    await service.delete_user(user_id)
    return UserDeleteResponse(message="Пользователь успешно удалён")
