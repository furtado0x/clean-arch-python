from abc import ABC
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from nubank_startup.application.steps.base import BaseStep
    from nubank_startup.domain.unit_of_work import UnitOfWorkAbstract


class StopUseCaseException(Exception):
    """Exceção para interromper a execução do use case."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class BaseUseCase(ABC):
    """
    Classe base para Use Cases que utilizam o padrão Chain of Responsibility.

    Cada Use Case é composto por uma lista de Steps que são executados em ordem.
    Se um Step lançar StopUseCaseException, a execução é interrompida.

    O Use Case recebe um UnitOfWork que gerencia a transação do banco.
    O commit é feito automaticamente ao final de todos os steps.
    """

    _steps: list[type["BaseStep"]]
    _uow: "UnitOfWorkAbstract"

    def __init__(self, steps: list[type["BaseStep"]]) -> None:
        self._steps = steps

    async def run(self) -> None:
        """Executa todos os steps do use case dentro de uma transação."""
        async with self._uow:
            for step_class in self._steps:
                step: BaseStep = step_class(use_case=self)
                await step.execute()
            await self._uow.commit()
