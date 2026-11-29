from pydantic import BaseModel, Field
from typing import Annotated, TypeVar, Generic

T = TypeVar("T")

class PaginationParams(BaseModel):
    page: Annotated[int, Field(gt=0)] = 1
    page_size: Annotated[int, Field(gt=0, le=100)] = 20

    @property
    def limit(self):
        return self.page_size

    @property
    def offset(self):
        return (self.page - 1) * self.page_size


class PaginatedResponse(BaseModel, Generic[T]):
