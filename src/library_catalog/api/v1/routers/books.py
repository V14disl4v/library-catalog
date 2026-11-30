from fastapi import APIRouter, Depends, status, Query
from uuid import UUID
from typing import Annotated

from src.library_catalog.api.dependencies import (
get_book_repository, get_openlibrary_client, get_book_service
)
from src.library_catalog.data.repositories.book_repository import BookRepository
from src.library_catalog.external.openlibrary.client import OpenLibraryClient
from src.library_catalog.domain.services.book_service import BookService
from src.library_catalog.api.v1.schemas.book import ShowBook, BookCreate, BookUpdate
from src.library_catalog.api.v1.schemas.common import PaginatedResponse, PaginationParams


BookRepo = Annotated[BookRepository, Depends(get_book_repository)]
OpenClient = Annotated[OpenLibraryClient, Depends(get_openlibrary_client)]
BookServiceDep = Annotated[BookService, Depends(get_book_service)]

router = APIRouter(
    prefix="/books",
    tags=["books"],
)

@router.get("/{book_id}",
            response_model=ShowBook,
            description="Получить информацию о конкретной книге по ID")
async def get_book(book_id: UUID, service: BookServiceDep) -> ShowBook:
    return await service.get_book(book_id)

@router.post("/",
             response_model=ShowBook,
             status_code=status.HTTP_201_CREATED,
             description="создание книги")
async def create_book(book: BookCreate, service: BookServiceDep) -> ShowBook:
    return await service.create_book(book)

@router.get("/",
            response_model=PaginatedResponse[ShowBook],
            description="Получить список книг с фильтрацией и пагинацией"
            )
async def get_books(service: BookServiceDep,
    pagination: Annotated[PaginationParams, Depends()],
    title: str | None = Query(None, description="Поиск по названию"),
    author: str | None = Query(None, description="Поиск по автору"),
    genre: str | None = Query(None, description="Фильтр по жанру"),
    year: int | None = Query(None, description="Фильтр по году"),
    available: bool | None = Query(None, description="Фильтр по доступности")
) -> PaginatedResponse[ShowBook]:
    books, total = await service.search_books(
        title=title,
        author=author,
        genre=genre,
        year=year,
        available=available,
        limit=pagination.limit,
        offset=pagination.offset,
    )

    return PaginatedResponse[ShowBook].create(books, total, pagination)

@router.patch(
    "/{book_id}",
    response_model=ShowBook,
    summary="Обновить книгу",
    description="Частичное обновление книги",
)
async def update_book(
    book_id: UUID,
    book_data: BookUpdate,
    service: BookServiceDep,
) -> ShowBook:
    return await service.update_book(book_id, book_data)


@router.delete(
    "/{book_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить книгу",
)
async def delete_book(
    book_id: UUID,
    service: BookServiceDep,
) -> None:
    await service.delete_book(book_id)