from functools import lru_cache

from fastapi import Depends
from src.library_catalog.core.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated

from src.library_catalog.data.repositories.book_repository import BookRepository
from src.library_catalog.external.openlibrary.client import OpenLibraryClient
from src.library_catalog.core.config import settings
from src.library_catalog.domain.services.book_service import BookService

DbSessionDep = Annotated[AsyncSession, Depends(get_db)]

async def get_book_repository(
        session: Annotated[AsyncSession, Depends(get_db)]
) -> BookRepository:
    return BookRepository(session)

@lru_cache
def get_openlibrary_client() -> OpenLibraryClient:
    return OpenLibraryClient(
        base_url=settings.openlibrary_base_url,
        timeout=settings.openlibrary_timeout,
    )

async def get_book_service(
        repository: Annotated[BookRepository, Depends(get_book_repository)],
        client: Annotated[OpenLibraryClient, Depends(get_openlibrary_client)]
) -> BookService:
    return BookService(repository, client)

