from types import TracebackType
from typing import Callable

from sqlalchemy.orm import Session

from nubank_startup.adapters.fastapi.repositories.sqlalchemy_conta_repository import (
    SQLAlchemyContaRepository,
)
from nubank_startup.adapters.fastapi.repositories.sqlalchemy_transacao_repository import (
    SQLAlchemyTransacaoRepository,
)
from nubank_startup.domain.unit_of_work import UnitOfWorkAbstract


class SQLAlchemyUnitOfWork(UnitOfWorkAbstract):
    """
    Implementação SQLAlchemy do Unit of Work com conexão lazy.

    A sessão do banco de dados só é criada quando um repositório é acessado,
    evitando overhead em use cases que não precisam de acesso ao banco.

    Uso:
        async with SQLAlchemyUnitOfWork(session_factory) as uow:
            conta = await uow.contas.buscar_por_id(id)  # Sessão criada aqui
            conta.debitar(valor)
            await uow.contas.salvar(conta)
            await uow.commit()
    """

    def __init__(self, session_factory: Callable[[], Session]) -> None:
        self._session_factory = session_factory
        self._session: Session | None = None
        self._contas: SQLAlchemyContaRepository | None = None
        self._transacoes: SQLAlchemyTransacaoRepository | None = None

    def _ensure_session(self) -> None:
        """Cria a sessão e repositórios apenas quando necessário (lazy)."""
        if self._session is None:
            self._session = self._session_factory()
            self._contas = SQLAlchemyContaRepository(self._session)
            self._transacoes = SQLAlchemyTransacaoRepository(self._session)

    @property
    def contas(self) -> SQLAlchemyContaRepository:
        """Retorna o repositório de contas, criando sessão se necessário."""
        self._ensure_session()
        return self._contas  # type: ignore[return-value]

    @property
    def transacoes(self) -> SQLAlchemyTransacaoRepository:
        """Retorna o repositório de transações, criando sessão se necessário."""
        self._ensure_session()
        return self._transacoes  # type: ignore[return-value]

    async def __aenter__(self) -> "SQLAlchemyUnitOfWork":
        """Retorna self sem abrir conexão (lazy)."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Faz rollback se houver exceção, e fecha a sessão se foi aberta."""
        if self._session is not None:
            if exc_type is not None:
                await self.rollback()
            await self._close()

    async def commit(self) -> None:
        """Confirma todas as alterações da transação (no-op se sessão não foi aberta)."""
        if self._session is not None:
            self._session.commit()

    async def rollback(self) -> None:
        """Desfaz todas as alterações da transação (no-op se sessão não foi aberta)."""
        if self._session is not None:
            self._session.rollback()

    async def _close(self) -> None:
        """Fecha a sessão se foi aberta."""
        if self._session is not None:
            self._session.close()
            self._session = None
            self._contas = None
            self._transacoes = None
