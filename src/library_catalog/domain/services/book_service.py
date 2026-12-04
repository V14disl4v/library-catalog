from datetime import datetime
import logging

from ..mappers.book_mapper import BookMapper
from src.library_catalog.data.repositories.book_repository import BookRepository
from src.library_catalog.domain.exceptions import BookNotFoundException, InvalidPagesException, AppException, BookAlreadyExistsException
from src.library_catalog.api.v1.schemas.book import BookUpdate, BookCreate
from src.library_catalog.domain.exceptions import InvalidYearException, OpenLibraryException, OpenLibraryTimeoutException
from uuid import UUID

from ...api.v1.schemas.book import ShowBook
from ...external.openlibrary.client import OpenLibraryClient


logger = logging.getLogger(__name__)

class BookService:
    """Получаем книгу по id
    принимает объект BookRepository c открытой сессией
    возврает ShowBook либо raise BookNotFoundException
    """
    def __init__(self, book_repository: BookRepository, openlibrary: OpenLibraryClient):
        self.book_repo = book_repository
        self.ol_client = openlibrary

    async def _enrich_book_data(self, book_create: BookCreate) -> dict | None:
        result = await self.ol_client.enrich(book_create.title, book_create.author, book_create.isbn)
        return result or None

    @staticmethod
    def _validate_year(year: int):
        if 1000 > year or year > datetime.now().year:
            raise InvalidYearException(year)

    @staticmethod
    def _validate_pages(pages: int):
        if pages < 1:
            raise InvalidPagesException(pages)

    async def get_book(self, book_id: UUID) -> ShowBook:
        book = await self.book_repo.get_by_id(book_id)
        if book is None:
            raise BookNotFoundException(book_id)
        return BookMapper.to_show_book(book)

    async def delete_book(self, book_id: UUID) -> None:
        deleted = await self.book_repo.delete(book_id)
        if deleted == False:
            raise BookNotFoundException(book_id)

    async def search_books(
        self,
        title: str | None = None,
        author: str | None = None,
        genre: str | None = None,
        year: int | None = None,
        available: bool | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[ShowBook], int]:
        books = await self.book_repo.find_by_filters(
            title, author, genre, year, available, limit, offset
        )
        show_books = BookMapper.to_show_books(books)

        count_of_books = await self.book_repo.count_by_filters(
            title, author, genre, year, available,
        )
        return show_books, count_of_books

    async def update_book(self, book_id: UUID, book_upd: BookUpdate) -> ShowBook:
        book = await self.book_repo.get_by_id(book_id)
        if book is None:
            raise BookNotFoundException(book_id)
        data = book_upd.model_dump(exclude_unset=True)

        fields = ("title", "author", "year", "genre", "pages", "available")

        for field in fields:
            if field in data and data[field] is None:
                raise AppException(message=f"Field '{field}' cannot be null", status_code=400)

        if 'year' in data and data['year'] is not None:
            self._validate_year(data['year'])
        if 'pages' in data and data['pages'] is not None:
            self._validate_pages(data['pages'])

        obj = await self.book_repo.update(book.book_id, **data)

        if obj is None:
            raise BookNotFoundException(book.book_id)

        return BookMapper.to_show_book(obj)


    async def create_book(self, book_new: BookCreate) -> ShowBook:
        self._validate_year(book_new.year)
        self._validate_pages(book_new.pages)

        if book_new.isbn is not None:
            existing = await self.book_repo.find_by_isbn(book_new.isbn)
            if existing is not None:
                raise BookAlreadyExistsException(book_new.isbn)

        try:
            extra = await self._enrich_book_data(book_new)
        except (OpenLibraryException, OpenLibraryTimeoutException) as exc:
            logger.warning("Не удалось получить данные Open Library: %s", exc)
            extra = None

        data = book_new.model_dump(exclude_unset=True)
        data["extra"] = extra

        obj = await self.book_repo.create(**data)

        return BookMapper.to_show_book(obj)