from typing import TYPE_CHECKING

from nubank_startup.application.steps.base import BaseStep

if TYPE_CHECKING:
    from nubank_startup.application.use_cases.realizar_pix_use_case import RealizarPixUseCase


class NotificarDestinatarioStep(BaseStep["RealizarPixUseCase"]):
    """
    Step 7: Notifica o destinatário sobre o PIX recebido.
    """

    async def _run(self) -> None:
        notificacao_gateway = self.use_case.notificacao_gateway
        transacao = self.use_case.transacao
        conta_destino = self.use_case.conta_destino

        # Notifica o destinatário (fire and forget - não bloqueia em caso de falha)
        await notificacao_gateway.notificar_pix_recebido(
            conta_id=conta_destino.id,
            valor=str(transacao.valor),
            nome_pagador="Pagador",  # Em produção viria do usuário
        )
