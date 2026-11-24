from typing import Generic, TypeVar
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from sqlalchemy import select, inspect, func
from sqlalchemy.sql import ColumnElement
from base_repository import BaseRepository
from src.library_catalog.data.models.book import Book


class BookRepository(BaseRepository[Book]):

    def __init__(self, session: AsyncSession):
        super().__init__(session, Book)

    async def find_by_isbn(self, isbn: str) -> Book | None:
        stmt = select(Book).where(Book.isbn == isbn)
        return await self.session.scalar(stmt)

    async def find_by_filters(
            self,
            title: str | None = None,
            author: str | None = None,
            genre: str | None = None,
            year: int | None = None,
            available: bool | None = None,
            limit: int = 20,
            offset: int = 0,
    ) -> list[Book]:
        """Поиск книг с фильтрацией."""
        stmt = select(Book).order_by(Book.book_id)
        conditions = self.filters(title, author, genre, year, available)
        stmt = stmt.where(*conditions).limit(limit).offset(offset)
        result = await self.session.scalars(stmt)
        return list(result.all())


    async def count_by_filters(
            self,
            title: str | None = None,
            author: str | None = None,
            genre: str | None = None,
            year: int | None = None,
            available: bool | None = None,
    ) -> int:
        conditions = self.filters(title, author, genre, year, available)
        stmt = select(func.count(Book.book_id)).where(*conditions)
        return await self.session.scalar(stmt)


    def filters(self,
            title: str | None = None,
            author: str | None = None,
            genre: str | None = None,
            year: int | None = None,
            available: bool | None = None,) -> list[ColumnElement[bool]]:
        conditions = []
        if title is not None:
            conditions.append(Book.title.ilike(f'%{title}%'))
        if author is not None:
            conditions.append(Book.author.ilike(f'%{author}%'))
        if genre is not None:
            conditions.append(Book.genre == genre)
        if year is not None:
            conditions.append(Book.year == year)
        if available is not None:
            conditions.append(Book.available == available)
        return conditions