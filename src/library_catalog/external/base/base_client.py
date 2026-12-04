import httpx
from abc import ABC, abstractmethod
import asyncio
import logging

logger = logging.getLogger(__name__)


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
            is_last_attempt = attempt == total_attempts - 1
            logger.debug(
                "%s %s: attempt %d/%d", method, url, attempt + 1, total_attempts
            )

            try:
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
                status_code = exc.response.status_code
                is_server_error = 500 <= status_code < 600
                if is_last_attempt or not is_server_error:
                    raise
                reason = f"HTTP {status_code}"

            except httpx.TimeoutException:
                if is_last_attempt:
                    raise
                reason = "request timed out"

            delay = self.backoff * 2 ** attempt
            logger.warning(
                "%s %s failed (%s). Retrying in %.2f seconds",method,url,reason,delay,)
            await asyncio.sleep(self.backoff * 2 ** attempt)


    async def _get(self, path: str, **kwargs) -> dict:
        return await self._request("GET", path, **kwargs)

    async def close(self) -> None:
        await self.base_client.aclose()
