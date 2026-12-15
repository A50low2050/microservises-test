from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from db.database import engine, init_db
from users.api.v2.users import router as users_v2_router
from users.exception import EmailAlreadyExistsError, UserNotFoundError

VALIDATION_MESSAGES: dict[str, str] = {
    "missing": "это поле обязательно для заполнения",
    "string_too_short": "значение слишком короткое",
    "string_too_long": "значение слишком длинное",
    "string_pattern_mismatch": "вы ввели невалидный email",
    "string_type": "значение должно быть строкой",
    "bool_parsing": "значение должно быть true или false",
    "bool_type": "значение должно быть true или false",
    "int_parsing": "значение должно быть целым числом",
    "int_type": "значение должно быть целым числом",
    "uuid_parsing": "некорректный UUID",
    "uuid_type": "некорректный UUID",
    "json_invalid": "некорректный JSON в теле запроса",
}


def format_validation_error(error: Mapping[str, Any]) -> str:
    location_parts = (
        str(part)
        for part in error.get("loc", ())
        if part not in ("body", "query", "path", "header", "cookie")
    )
    field = ".".join(location_parts)
    error_type = str(error.get("type", ""))
    context = error.get("ctx") or {}

    if error_type == "value_error":
        if field == "email":
            message = "вы ввели невалидный email"
        elif "error" in context:
            message = str(context["error"])
        else:
            message = str(error.get("msg", "некорректное значение"))
            message = message.removeprefix("Value error, ")
    else:
        message = VALIDATION_MESSAGES.get(
            error_type,
            str(error.get("msg", "некорректное значение")),
        )

    if field:
        return f"Поле '{field}': {message}"
    return message


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    await init_db()
    yield
    await engine.dispose()


app = FastAPI(title="Users Service", lifespan=lifespan)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    messages = [format_validation_error(error) for error in exc.errors()]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": "; ".join(messages)},
    )


@app.exception_handler(UserNotFoundError)
async def user_not_found_handler(_request: Request, exc: UserNotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc)},
    )


@app.exception_handler(EmailAlreadyExistsError)
async def email_already_exists_handler(
    _request: Request,
    exc: EmailAlreadyExistsError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": str(exc)},
    )


app.include_router(users_v2_router, prefix="/api/v2/users")
