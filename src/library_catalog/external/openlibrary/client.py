from src.library_catalog.external.base.base_client import BaseApiClient
from src.library_catalog.domain.exceptions import OpenLibraryTimeoutException, OpenLibraryException
import httpx
from src.library_catalog.external.openlibrary.schemas import OpenLibrarySearchDoc, OpenLibrarySearchResponse
from pydantic import ValidationError


class OpenLibraryClient(BaseApiClient):
    def __init__(self, base_url: str = "https://openlibrary.org", timeout: float = 10.0,):
        super().__init__(base_url, timeout=timeout)

    def client_name(self):
        return "openlibrary"

    async def _get(self, path: str, **kwargs) -> dict:
        try:
            return await self._request("GET", path, **kwargs)
        except httpx.TimeoutException as exc:
            raise OpenLibraryTimeoutException(self.timeout) from exc
        except httpx.HTTPError as exc:
            raise OpenLibraryException(str(exc)) from exc

    def _parse_search_response(self, response: dict | None) -> dict:
        if response is None:
            return {}

        try:
            parsed_response = OpenLibrarySearchResponse.model_validate(response)
        except ValidationError as exc:
            raise OpenLibraryException("Invalid search response") from exc

        if not parsed_response.docs:
            return {}

        return self._extract_book_data(parsed_response.docs[0])


    async def search_by_isbn(self, isbn: str) -> dict:
        response = await self._get("/search.json", params={"isbn": isbn,
                                                           "limit": 1, "fields": "title,cover_i,subject,"
                                                                                 "publisher,language,ratings_average"})

        return self._parse_search_response(response)


    async def search_by_title_author(self, title: str, author: str) -> dict:
        response = await self._get("/search.json", params={"title": title, "author": author,
                                                           "limit": 1, "fields": "title,cover_i,subject,"
                                                                                 "publisher,language,ratings_average"})

        return self._parse_search_response(response)


    def _extract_book_data(self, obj: OpenLibrarySearchDoc) -> dict:
        result = {}

        if obj.cover_i:
            result["cover_url"] = f"https://covers.openlibrary.org/b/id/{obj.cover_i}-L.jpg"

        if obj.subject:
            result["subjects"] = obj.subject[:10]

        if obj.language:
            result["language"] = obj.language[0]

        if obj.publisher:
            result["publisher"] = obj.publisher[0]

        if obj.ratings_average is not None:
            result["rating"] = obj.ratings_average

        return result


    async def enrich(self, title: str, author: str, isbn=None) -> dict:
        if isbn is not None:
            result = await self.search_by_isbn(isbn)
            if result:
                return result
        result = await self.search_by_title_author(title, author)
        return result