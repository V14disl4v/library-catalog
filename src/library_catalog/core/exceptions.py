from uuid import UUID
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

class AppException(Exception):
    def __init__(self, message: str, status_code: int = 404):
        self.message = message
        self.status_code = status_code
        super().__init__(message)

    def __str__(self) -> str:
        return f'Ошибка: {self.message}'

class NotFoundException(AppException):
    def __init__(self, resource: str, identifier: int | UUID):
        self.resource = resource
        self.identifier = identifier
        self.message = f'{self.resource} with id {self.identifier} not found'
        super().__init__(self.message)


def register_exception_handlers(app: FastAPI) -> None:
    """Зарегистрировать обработчики исключений."""

    @app.exception_handler(AppException)
    async def app_exception_handler(_request: Request, exc: AppException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message},
        )