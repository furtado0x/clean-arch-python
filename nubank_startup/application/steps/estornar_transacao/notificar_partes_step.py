from typing import TYPE_CHECKING

from nubank_startup.application.dtos import EstornarTransacaoOutput
from nubank_startup.application.steps.base import BaseStep

if TYPE_CHECKING:
    from nubank_startup.application.use_cases.estornar_transacao_use_case import (
        EstornarTransacaoUseCase,
    )


class NotificarPartesStep(BaseStep["EstornarTransacaoUseCase"]):
    """
    Step 5: Notifica as partes envolvidas sobre o estorno e gera output.
    """

    async def _run(self) -> None:
        notificacao_gateway = self.use_case.notificacao_gateway

        transacao_original = self.use_case.transacao_original
        transacao_estorno = self.use_case.transacao_estorno
        input_dto = self.use_case.input_dto

        # Notifica quem fez o estorno (recebeu o valor de volta)
        await notificacao_gateway.notificar_estorno_realizado(
            conta_id=transacao_original.conta_origem_id,
            valor=str(transacao_original.valor),
            transacao_id=transacao_original.id,
        )

        # Notifica quem teve o valor devolvido (perdeu o valor)
        await notificacao_gateway.notificar_estorno_recebido(
            conta_id=transacao_original.conta_destino_id,
            valor=str(transacao_original.valor),
            transacao_id=transacao_original.id,
        )

        # Gera o output
        output = EstornarTransacaoOutput(
            transacao_estorno_id=transacao_estorno.id,
            transacao_original_id=transacao_original.id,
            valor=str(transacao_original.valor),
            conta_origem_id=transacao_original.conta_origem_id,
            conta_destino_id=transacao_original.conta_destino_id,
            data_estorno=transacao_estorno.data_efetivacao.isoformat(),
            motivo=input_dto.motivo,
        )

        self.use_case.output_dto = output
