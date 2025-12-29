from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Generic, TypeVar

if TYPE_CHECKING:
    from nubank_startup.application.use_cases.base import BaseUseCase

T = TypeVar("T", bound="BaseUseCase")


class BaseStep(ABC, Generic[T]):
    """
    Classe base para Steps de um Use Case.

    Cada Step representa uma unidade de trabalho dentro do Use Case.
    Steps têm acesso ao contexto do Use Case através do atributo `use_case`.
    """

    def __init__(self, use_case: T) -> None:
        self.use_case = use_case

    async def execute(self) -> None:
        """Template method que executa o step."""
        await self._run()

    @abstractmethod
    async def _run(self) -> None:
        """Implementação específica do step."""
        ...
