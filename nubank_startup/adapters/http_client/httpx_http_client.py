from typing import Any

import httpx

from nubank_startup.domain.http_client import HttpClientAbstract


class HttpxHttpClient(HttpClientAbstract):
    """
    Implementação do HttpClient usando HTTPX.

    HTTPX é uma biblioteca async-first, compatível com a interface requests.
    """

    def __init__(self) -> None:
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        """Lazy initialization do client."""
        if self._client is None:
            self._client = httpx.AsyncClient()
        return self._client

    def _parse_response(self, response: httpx.Response) -> tuple[bool, Any]:
        """Parseia a resposta HTTP."""
        success = response.is_success

        try:
            data = response.json()
        except Exception:
            data = response.text

        return success, data

    async def get(
        self,
        url: str,
        headers: dict[str, str] | None = None,
        timeout: int = 30,
    ) -> tuple[bool, Any]:
        """Executa requisição GET."""
        client = await self._get_client()
        try:
            response = await client.get(url, headers=headers, timeout=timeout)
            return self._parse_response(response)
        except httpx.RequestError as e:
            return False, {"error": str(e)}

    async def post(
        self,
        url: str,
        headers: dict[str, str] | None = None,
        json: dict | None = None,
        timeout: int = 30,
    ) -> tuple[bool, Any]:
        """Executa requisição POST."""
        client = await self._get_client()
        try:
            response = await client.post(url, headers=headers, json=json, timeout=timeout)
            return self._parse_response(response)
        except httpx.RequestError as e:
            return False, {"error": str(e)}

    async def put(
        self,
        url: str,
        headers: dict[str, str] | None = None,
        json: dict | None = None,
        timeout: int = 30,
    ) -> tuple[bool, Any]:
        """Executa requisição PUT."""
        client = await self._get_client()
        try:
            response = await client.put(url, headers=headers, json=json, timeout=timeout)
            return self._parse_response(response)
        except httpx.RequestError as e:
            return False, {"error": str(e)}

    async def delete(
        self,
        url: str,
        headers: dict[str, str] | None = None,
        timeout: int = 30,
    ) -> tuple[bool, Any]:
        """Executa requisição DELETE."""
        client = await self._get_client()
        try:
            response = await client.delete(url, headers=headers, timeout=timeout)
            return self._parse_response(response)
        except httpx.RequestError as e:
            return False, {"error": str(e)}

    async def close(self) -> None:
        """Fecha o client HTTP."""
        if self._client:
            await self._client.aclose()
            self._client = None
