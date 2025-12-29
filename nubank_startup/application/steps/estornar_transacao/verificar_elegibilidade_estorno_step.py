from typing import TYPE_CHECKING

from nubank_startup.application.steps.base import BaseStep

if TYPE_CHECKING:
    from nubank_startup.application.use_cases.estornar_transacao_use_case import (
        EstornarTransacaoUseCase,
    )


class VerificarElegibilidadeEstornoStep(BaseStep["EstornarTransacaoUseCase"]):
    """
    Step 2: Verifica se a transação pode ser estornada (status, prazo, tipo).
    """

    async def _run(self) -> None:
        transacao = self.use_case.transacao_original

        # A própria entidade contém as regras de negócio
        transacao.verificar_elegibilidade_estorno(dias_limite=7)
