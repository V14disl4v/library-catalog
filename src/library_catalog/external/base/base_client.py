import httpx
from abc import ABC, abstractmethod
import asyncio


class BaseApiClient(ABC):
    def __init__(self, base_url: str, timeout: float = 10.0, retries: int = 3, backoff: float = 0.5):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retries = retries
        self.backoff = backoff
        self.base_client = httpx.AsyncClient(timeout=timeout)

    @abstractmethod
    def client_name(self):
        pass

    def _build_url(self, path):
        return f"{self.base_url}/{path.lstrip('/')}"

    async def _request(
            self,
            method: str,
            path: str,
            params: dict | None = None,
            json: dict | None = None,
            headers: dict | None = None,
    ) -> dict | None:
        url = self._build_url(path)

        total_attempts = max(1, self.retries)

        for attempt in range(total_attempts):
            try:
                is_last_attempt = attempt == self.retries - 1
                response = await self.base_client.request(
                    method=method,
                    url=url,
                    params=params,
                    json=json,
                    headers=headers,
                )
                response.raise_for_status()
                if not response.content:
                    return None
                return response.json()

            except httpx.HTTPStatusError as exc:
                is_server_error = 500 <= exc.response.status_code < 600
                if not is_server_error or is_last_attempt:
                    raise
                await asyncio.sleep(self.backoff * 2 ** attempt)

            except httpx.TimeoutException as exc:
                if is_last_attempt:
                    raise
                await asyncio.sleep(self.backoff * 2 ** attempt)

    async def _get(self, path: str, **kwargs) -> dict:
        return await self._request("GET", path, **kwargs)

    async def close(self) -> None:
        await self.base_client.aclose()
