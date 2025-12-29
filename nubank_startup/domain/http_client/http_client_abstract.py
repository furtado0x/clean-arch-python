from abc import ABC, abstractmethod
from typing import Any


class HttpClientAbstract(ABC):
    """
    Interface abstrata para cliente HTTP.

    Desacopla a aplicação da biblioteca HTTP específica (httpx, aiohttp, etc).
    Retorna tuple[bool, Any] onde:
    - bool: True se requisição foi bem sucedida (status 2xx)
    - Any: Dados da resposta (JSON parseado ou texto)
    """

    @abstractmethod
    async def get(
        self,
        url: str,
        headers: dict[str, str] | None = None,
        timeout: int = 30,
    ) -> tuple[bool, Any]:
        """Executa requisição GET."""
        ...

    @abstractmethod
    async def post(
        self,
        url: str,
        headers: dict[str, str] | None = None,
        json: dict | None = None,
        timeout: int = 30,
    ) -> tuple[bool, Any]:
        """Executa requisição POST."""
        ...

    @abstractmethod
    async def put(
        self,
        url: str,
        headers: dict[str, str] | None = None,
        json: dict | None = None,
        timeout: int = 30,
    ) -> tuple[bool, Any]:
        """Executa requisição PUT."""
        ...

    @abstractmethod
    async def delete(
        self,
        url: str,
        headers: dict[str, str] | None = None,
        timeout: int = 30,
    ) -> tuple[bool, Any]:
        """Executa requisição DELETE."""
        ...
