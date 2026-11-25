from uuid import UUID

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