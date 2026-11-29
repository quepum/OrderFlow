from fastapi import FastAPI, Request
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
    """Register domain-to-HTTP exception handlers."""
    @app.exception_handler(NotFoundError)
    async def not_found_error(request: Request, exception: NotFoundError) -> JSONResponse:
        """Map NotFoundError to HTTP 404."""
        return JSONResponse(status_code=404, content={"detail": str(exception)})

    @app.exception_handler(ConflictError)
    async def conflict_handler(request: Request, exception: ConflictError) -> JSONResponse:
        """Map ConflictError to HTTP 409."""
        return JSONResponse(status_code=409, content={"detail": str(exception)})

    @app.exception_handler(InvalidRequestError)
    async def invalid_request_error(request: Request, exception: InvalidRequestError) -> JSONResponse:
        """Map invalid SQLAlchemy requests to HTTP 400."""
        return JSONResponse(status_code=400, content={"detail": str(exception)})

    @app.exception_handler(AuthenticationError)
    async def authentication_error(request: Request, exception:   AuthenticationError) -> JSONResponse:
        """Map AuthenticationError to HTTP 401."""
        return JSONResponse(status_code=401, content={"detail": str(exception)})

    @app.exception_handler(ForbiddenError)
    async def forbidden_error(request: Request, exception: ForbiddenError) -> JSONResponse:
        """Map ForbiddenError to HTTP 403."""
        return JSONResponse(status_code=403, content={"detail": str(exception)})

    @app.exception_handler(ServiceUnavailableError)
    async def service_unavailable_error(
        request: Request, exception: ServiceUnavailableError
    ) -> JSONResponse:
        """Map ServiceUnavailableError to HTTP 503."""
        return JSONResponse(status_code=503, content={"detail": str(exception)})