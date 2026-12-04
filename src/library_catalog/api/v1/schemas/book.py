from uuid import UUID
from pydantic import BaseModel, Field, field_validator
from typing import Annotated
from datetime import datetime
from src.library_catalog.domain.exceptions import AppException

class BookBase(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=500)]
    author: Annotated[str, Field(min_length=1, max_length=300)]
    year: Annotated[int, Field(ge=1000, le=2100)]
    genre: Annotated[str, Field(min_length=1, max_length=100)]
    pages: Annotated[int, Field(gt=0)]

class ShowBook(BookBase):
    """Схема для отображения книги Response. Описывает ответ FastAPI"""
    book_id: UUID
    available: bool
    isbn: str | None
    description: str | None
    extra: dict | None
    created_at: datetime
    updated_at: datetime

class BookUpdate(BaseModel):
    title: str | None = None
    author: str | None = None
    year: int | None = None
    genre: str | None = None
    pages: int | None = None
    available: bool = None
    isbn: str | None = None
    description: str | None = None

class BookCreate(BookBase):
    isbn: Annotated[str | None, Field(min_length=10, max_length=20)] = None
    description: Annotated[str | None, Field(max_length=5000)] = None

    @field_validator('isbn')
    @classmethod
    def _validate_isbn(cls, isbn):
        if isbn is not None:
            isbn_upd = isbn.replace(' ', '').replace('-', '')
            if len(isbn_upd) not in (10, 13):
                raise ValueError("Invalid ISBN")
            digits = isbn_upd
            if len(isbn_upd) == 10 and isbn_upd.endswith("X"):
                digits = isbn_upd[:-1]
            if not digits.isdigit():
                raise ValueError("Invalid ISBN")
        return isbn
