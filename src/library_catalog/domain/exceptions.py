from uuid import UUID
from src.library_catalog.core.exceptions import NotFoundException, AppException
from datetime import datetime

class BookNotFoundException(NotFoundException):
    def __init__(self, book_id: UUID):
        self.book_id = book_id
        super().__init__(resource='Book', identifier=self.book_id)

class BookAlreadyExistsException(AppException):
    def __init__(self, isbn: str):
        self.isbn = isbn
        super().__init__(message=f'Book with ISBN {self.isbn} already exists', status_code=409)

class InvalidYearException(AppException):
    """Недопустимый год издания."""
    def __init__(self, year: int):
        current_year = datetime.now().year
        super().__init__(
            message=f"Year {year} is invalid (must be 1000-{current_year})",
            status_code=400,
        )

class InvalidPagesException(AppException):
    """Недопустимое количество страниц."""
    def __init__(self, pages: int):
        super().__init__(
            message=f"Pages count must be positive, got {pages}",
            status_code=400,
        )


class OpenLibraryException(AppException):
    """Ошибка API Open Library."""
    def __init__(self, message: str):
        super().__init__(
            message=f"Open Library API error: {message}",
            status_code=503,
        )


class OpenLibraryTimeoutException(AppException):
    """Истекло время ожидания ответа от Open Library."""
    def __init__(self, timeout: float):
        super().__init__(
            message=f"Open Library API timeout after {timeout}s",
            status_code=504,
        )