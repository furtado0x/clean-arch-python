"""
Unit of Work para Django com transação lazy.

A transação só é iniciada quando um repositório é acessado,
evitando overhead em use cases que não precisam de banco.
"""

from types import TracebackType

from asgiref.sync import sync_to_async
from django.db import transaction

from nubank_startup.adapters.django.repositories.django_conta_repository import (
    DjangoContaRepository,
)
from nubank_startup.adapters.django.repositories.django_transacao_repository import (
    DjangoTransacaoRepository,
)
from nubank_startup.domain.unit_of_work import UnitOfWorkAbstract


class DjangoUnitOfWork(UnitOfWorkAbstract):
    """
    Implementação Django do Unit of Work com transação lazy.

    A transação atômica só é iniciada quando um repositório é acessado,
    evitando overhead em use cases que não precisam de acesso ao banco.

    Uso:
        async with DjangoUnitOfWork() as uow:
            conta = await uow.contas.buscar_por_id(id)  # Transação iniciada aqui
            conta.debitar(valor)
            await uow.contas.salvar(conta)
            await uow.commit()
    """

    def __init__(self) -> None:
        self._atomic: transaction.Atomic | None = None
        self._transaction_started = False
        self._contas: DjangoContaRepository | None = None
        self._transacoes: DjangoTransacaoRepository | None = None

    def _ensure_transaction(self) -> None:
        """Inicia a transação e cria repositórios apenas quando necessário (lazy)."""
        if not self._transaction_started:
            self._atomic = transaction.atomic()
            self._atomic.__enter__()
            self._contas = DjangoContaRepository()
            self._transacoes = DjangoTransacaoRepository()
            self._transaction_started = True

    @property
    def contas(self) -> DjangoContaRepository:
        """Retorna o repositório de contas, iniciando transação se necessário."""
        self._ensure_transaction()
        return self._contas  # type: ignore[return-value]

    @property
    def transacoes(self) -> DjangoTransacaoRepository:
        """Retorna o repositório de transações, iniciando transação se necessário."""
        self._ensure_transaction()
        return self._transacoes  # type: ignore[return-value]

    async def __aenter__(self) -> "DjangoUnitOfWork":
        """Retorna self sem iniciar transação (lazy)."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Finaliza a transação se foi iniciada. Faz rollback se houver exceção."""
        if self._transaction_started and self._atomic:
            await sync_to_async(self._atomic.__exit__)(exc_type, exc_val, exc_tb)
            self._transaction_started = False
            self._contas = None
            self._transacoes = None

    async def commit(self) -> None:
        """
        Confirma todas as alterações da transação (no-op se transação não foi iniciada).

        No Django, o commit é feito automaticamente quando o context manager
        do atomic() termina sem exceção. Este método existe para manter
        compatibilidade com a interface.
        """
        pass

    async def rollback(self) -> None:
        """
        Desfaz todas as alterações da transação (no-op se transação não foi iniciada).

        No Django, o rollback é feito automaticamente quando o context manager
        do atomic() termina com exceção.
        """
        if self._transaction_started and self._atomic:
            await sync_to_async(transaction.set_rollback)(True)
