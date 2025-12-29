from typing import TYPE_CHECKING

from nubank_startup.application.steps.base import BaseStep
from nubank_startup.application.use_cases.base import StopUseCaseException
from nubank_startup.domain.exceptions import ContaNaoEncontradaException

if TYPE_CHECKING:
    from nubank_startup.application.use_cases.realizar_pix_use_case import RealizarPixUseCase


class VerificarContaAtivaStep(BaseStep["RealizarPixUseCase"]):
    """
    Step 2: Verifica se a conta de origem está ativa.
    """

    async def _run(self) -> None:
        conta_origem_id = self.use_case.input_dto.conta_origem_id

        # Busca a conta de origem
        conta_origem = await self.use_case._uow.contas.buscar_por_id(conta_origem_id)

        if not conta_origem:
            raise ContaNaoEncontradaException(
                f"Conta de origem não encontrada: {conta_origem_id}"
            )

        if not conta_origem.esta_ativa():
            raise StopUseCaseException(
                f"Conta de origem está {conta_origem.status.value}. Não é possível realizar PIX."
            )

        # Salva no contexto do use case
        self.use_case.conta_origem = conta_origem
