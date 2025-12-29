from typing import TYPE_CHECKING

from nubank_startup.application.dtos import RealizarPixOutput
from nubank_startup.application.steps.base import BaseStep

if TYPE_CHECKING:
    from nubank_startup.application.use_cases.realizar_pix_use_case import RealizarPixUseCase


class EmitirComprovanteStep(BaseStep["RealizarPixUseCase"]):
    """
    Step 8: Gera o comprovante/output do PIX realizado.
    """

    async def _run(self) -> None:
        transacao = self.use_case.transacao
        input_dto = self.use_case.input_dto

        output = RealizarPixOutput(
            transacao_id=transacao.id,
            valor=str(transacao.valor),
            conta_origem_id=transacao.conta_origem_id,
            conta_destino_id=transacao.conta_destino_id,
            chave_pix_destino=str(input_dto.chave_pix_destino),
            data_efetivacao=transacao.data_efetivacao.isoformat(),
            descricao=transacao.descricao,
        )

        self.use_case.output_dto = output
