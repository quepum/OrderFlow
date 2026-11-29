from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import InvalidRequestError
from starlette.responses import JSONResponse

from app.core.exceptions import (
    AuthenticationError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    ServiceUnavailableError,
)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(NotFoundError)
    async def not_found_error(request: Request, exception: NotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exception)})

    @app.exception_handler(ConflictError)
    async def conflict_handler(request: Request, exception: ConflictError) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exception)})

    @app.exception_handler(InvalidRequestError)
    async def invalid_request_error(request: Request, exception: InvalidRequestError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exception)})

    @app.exception_handler(AuthenticationError)
    async def authentication_error(request: Request, exception:   AuthenticationError) -> JSONResponse:
        return JSONResponse(status_code=401, content={"detail": str(exception)})

    @app.exception_handler(ForbiddenError)
    async def forbidden_error(request: Request, exception: ForbiddenError) -> JSONResponse:
        return JSONResponse(status_code=403, content={"detail": str(exception)})

    @app.exception_handler(ServiceUnavailableError)
    async def service_unavailable_error(
        request: Request, exception: ServiceUnavailableError
    ) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": str(exception)})