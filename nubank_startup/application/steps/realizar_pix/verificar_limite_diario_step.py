from datetime import date
from typing import TYPE_CHECKING

from nubank_startup.application.steps.base import BaseStep
from nubank_startup.domain.value_objects import Dinheiro

if TYPE_CHECKING:
    from nubank_startup.application.use_cases.realizar_pix_use_case import RealizarPixUseCase


class VerificarLimiteDiarioStep(BaseStep["RealizarPixUseCase"]):
    """
    Step 4: Verifica se o valor do PIX não ultrapassa o limite diário.
    """

    async def _run(self) -> None:
        conta_origem = self.use_case.conta_origem
        valor = Dinheiro(valor=self.use_case.input_dto.valor)

        # Calcula o total de PIX já realizado no dia
        total_usado_hoje = await self.use_case._uow.contas.calcular_total_pix_dia(
            conta_id=conta_origem.id,
            data=date.today(),
        )

        # Verifica limite diário (regra de negócio na entidade)
        conta_origem.verificar_limite_diario(valor, total_usado_hoje)
