from pydantic import BaseModel


class OpenLibrarySearchDoc(BaseModel):
    title: str
    author_name: list[str] | None = None
    cover_i: int | None = None
    subject: list[str] | None = None
    publisher: list[str] | None = None
    language: list[str] | None = None
    ratings_average: float | None = None

class OpenLibrarySearchResponse(BaseModel):
    """Ответ Open Library на запрос к /search.json."""
    numFound: int
    docs: list[OpenLibrarySearchDoc]