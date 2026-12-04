from pydantic import BaseModel, Field
from typing import Annotated, TypeVar, Generic
import math

T = TypeVar("T")

class PaginationParams(BaseModel):
    """Параметры для пагинации"""
    page: Annotated[int, Field(gt=0)] = 1
    page_size: Annotated[int, Field(gt=0, le=100)] = 20

    @property
    def limit(self) -> int:
        return self.page_size

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size



class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T] # элементы на текущей странице
    total: Annotated[int, Field(ge=0, description="всего элементов по фильтрам")]
    page: Annotated[int, Field(gt=0, description="номер запрошенной страницы")]
    page_size: Annotated[int, Field(gt=0, le=100, description="сколько книг максимум помещается на странице")]
    pages: Annotated[int, Field(ge=0, description="сколько всего страниц при таком размере")]

    @classmethod
    def create(cls, items: list[T], total: int, params: PaginationParams, ):
        pages = math.ceil(total / params.page_size)

        return cls(
            items=items,
            total=total,
            page=params.page,
            page_size=params.page_size,
            pages=pages
        )


class HealthCheckResponse(BaseModel):
    status: str = 'healthy'
    database: str = 'connected'

