from types import TracebackType

from nubank_startup.adapters.repositories.in_memory_conta_repository import InMemoryContaRepository
from nubank_startup.adapters.repositories.in_memory_transacao_repository import InMemoryTransacaoRepository
from nubank_startup.domain.unit_of_work import UnitOfWorkAbstract


class InMemoryUnitOfWork(UnitOfWorkAbstract):
    """
    Implementação in-memory do Unit of Work para testes.

    Usa os repositórios in-memory existentes.
    """

    def __init__(
        self,
        conta_repository: InMemoryContaRepository | None = None,
        transacao_repository: InMemoryTransacaoRepository | None = None,
    ) -> None:
        self.contas = conta_repository or InMemoryContaRepository()
        self.transacoes = transacao_repository or InMemoryTransacaoRepository()
        self._committed = False

    async def __aenter__(self) -> "InMemoryUnitOfWork":
        """Inicia uma transação (no-op para in-memory)."""
        self._committed = False
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Finaliza a transação."""
        if exc_type is not None:
            await self.rollback()

    async def commit(self) -> None:
        """Confirma as alterações (no-op para in-memory, dados já estão em memória)."""
        self._committed = True

    async def rollback(self) -> None:
        """
        Desfaz as alterações.

        Nota: Para uma implementação completa, seria necessário
        manter snapshots dos dados e restaurá-los no rollback.
        """
        pass

    @property
    def committed(self) -> bool:
        """Retorna se commit foi chamado (útil para testes)."""
        return self._committed
