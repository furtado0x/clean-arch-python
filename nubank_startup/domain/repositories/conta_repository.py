from abc import ABC, abstractmethod
from datetime import date
from uuid import UUID

from nubank_startup.domain.entities import Conta
from nubank_startup.domain.value_objects import ChavePix, Dinheiro


class ContaRepositoryAbstract(ABC):
    """Interface para o repositório de contas."""

    @abstractmethod
    async def buscar_por_id(self, conta_id: UUID) -> Conta | None:
        """Busca uma conta pelo ID."""
        ...

    @abstractmethod
    async def buscar_por_chave_pix(self, chave_pix: ChavePix) -> Conta | None:
        """Busca uma conta pela chave PIX."""
        ...

    @abstractmethod
    async def salvar(self, conta: Conta) -> Conta:
        """Salva ou atualiza uma conta."""
        ...

    @abstractmethod
    async def calcular_total_pix_dia(self, conta_id: UUID, data: date) -> Dinheiro:
        """Calcula o total de PIX enviados no dia."""
        ...

    @abstractmethod
    async def listar(self, skip: int = 0, limit: int = 100) -> list[Conta]:
        """Lista contas com paginação."""
        ...

    @abstractmethod
    async def contar_total(self) -> int:
        """Conta o total de contas."""
        ...

    @abstractmethod
    async def salvar_chave_pix(self, conta_id: UUID, chave_pix: str, tipo: str) -> None:
        """Salva uma chave PIX para uma conta."""
        ...

    @abstractmethod
    async def buscar_chave_pix(self, conta_id: UUID) -> str | None:
        """Busca a primeira chave PIX de uma conta."""
        ...
