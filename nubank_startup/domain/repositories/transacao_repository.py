from abc import ABC, abstractmethod
from uuid import UUID

from nubank_startup.domain.entities import Transacao


class TransacaoRepositoryAbstract(ABC):
    """Interface para o repositório de transações."""

    @abstractmethod
    async def buscar_por_id(self, transacao_id: UUID) -> Transacao | None:
        """Busca uma transação pelo ID."""
        ...

    @abstractmethod
    async def salvar(self, transacao: Transacao) -> Transacao:
        """Salva ou atualiza uma transação."""
        ...

    @abstractmethod
    async def existe_estorno_para_transacao(self, transacao_original_id: UUID) -> bool:
        """Verifica se já existe um estorno para a transação."""
        ...
