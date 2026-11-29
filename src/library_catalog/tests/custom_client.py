import asyncio

from src.library_catalog.external.openlibrary.client import OpenLibraryClient
from src.library_catalog.api.v1.schemas.common import PaginationParams

async def main() -> None:
    client = OpenLibraryClient()
    try:
        result = await client.search_by_isbn("9780441172719")
        print(result)
    finally:
        await client.close()
