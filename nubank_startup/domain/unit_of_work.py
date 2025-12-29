from abc import ABC, abstractmethod
from types import TracebackType

from nubank_startup.domain.repositories import ContaRepositoryAbstract, TransacaoRepositoryAbstract


class UnitOfWorkAbstract(ABC):
    """
    Interface abstrata para Unit of Work.

    O UoW gerencia a transação do banco de dados e agrupa os repositories,
    garantindo que todas as operações sejam atômicas (tudo ou nada).

    Uso:
        async with uow:
            conta = await uow.contas.buscar_por_id(id)
            conta.debitar(valor)
            await uow.contas.salvar(conta)
            await uow.commit()
    """

    contas: ContaRepositoryAbstract
    transacoes: TransacaoRepositoryAbstract

    @abstractmethod
    async def __aenter__(self) -> "UnitOfWorkAbstract":
        """Inicia uma nova transação."""
        ...

    @abstractmethod
    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Finaliza a transação. Faz rollback se houver exceção."""
        ...

    @abstractmethod
    async def commit(self) -> None:
        """Confirma todas as alterações da transação."""
        ...

    @abstractmethod
    async def rollback(self) -> None:
        """Desfaz todas as alterações da transação."""
        ...
