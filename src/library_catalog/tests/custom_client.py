from src.library_catalog.api.v1.schemas.common import (
    PaginatedResponse,
    PaginationParams,
)

params = PaginationParams(page=1, page_size=20)
response = PaginatedResponse[int].create(
    items=[41, 42], total=0, params=params
)

print(response.model_dump())