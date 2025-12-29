from typing import TYPE_CHECKING

from nubank_startup.application.steps.base import BaseStep
from nubank_startup.domain.exceptions import SaldoInsuficienteException
from nubank_startup.domain.value_objects import Dinheiro

if TYPE_CHECKING:
    from nubank_startup.application.use_cases.realizar_pix_use_case import RealizarPixUseCase


class VerificarSaldoStep(BaseStep["RealizarPixUseCase"]):
    """
    Step 3: Verifica se a conta de origem tem saldo suficiente.
    """

    async def _run(self) -> None:
        conta_origem = self.use_case.conta_origem
        valor = Dinheiro(valor=self.use_case.input_dto.valor)

        if not conta_origem.saldo.eh_suficiente_para(valor):
            raise SaldoInsuficienteException(
                f"Saldo insuficiente. Disponível: {conta_origem.saldo}, Necessário: {valor}"
            )
