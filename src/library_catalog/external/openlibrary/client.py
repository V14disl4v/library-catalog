from src.library_catalog.external.base.base_client import BaseApiClient
from src.library_catalog.domain.exceptions import OpenLibraryTimeoutException, OpenLibraryException
import httpx
from src.library_catalog.external.openlibrary.schemas import OpenLibrarySearchDoc, OpenLibrarySearchResponse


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


    async def search_by_isbn(self, isbn: str) -> dict:
        response = await self._get("/search.json", params={"isbn": isbn,
                                                           "limit": 1, "fields": "title,cover_i,subject"})

        if response is None:
            return {}

        validate = OpenLibrarySearchResponse.model_validate(response)

        if not validate.docs:
            return {}

        return self._extract_book_data(validate.docs[0])


    async def search_by_title_author(self, title: str, author: str) -> dict:
        response = await self._get("/search.json", params={"title": title, "author": author,
                                                           "limit": 1, "fields": "cover_i,subject"})
        docs = response.get("docs", []) if response else []
        return self._extract_book_data(docs[0]) if docs else {}

    def _extract_book_data(self, doc: dict) -> dict:
        result = {}

        cover_id = doc.get("cover_i")
        if cover_id:
            result["cover_url"] = f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg"

        subject = doc.get("subject")
        if subject:
            result["subjects"] = subject[:10]

        return result


    async def enrich(self, title: str, author: str, isbn=None) -> dict:
        if isbn is not None:
            result = await self.search_by_isbn(isbn)
            if result:
                return result
        result = await self.search_by_title_author(title, author)
        return result