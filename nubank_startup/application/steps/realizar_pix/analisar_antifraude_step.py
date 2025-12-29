from typing import TYPE_CHECKING

from nubank_startup.application.steps.base import BaseStep
from nubank_startup.domain.exceptions import TransacaoSuspeitaException
from nubank_startup.domain.gateways import RiscoTransacao

if TYPE_CHECKING:
    from nubank_startup.application.use_cases.realizar_pix_use_case import RealizarPixUseCase


class AnalisarAntiFraudeStep(BaseStep["RealizarPixUseCase"]):
    """
    Step 5: Analisa a transação em busca de fraude.
    """

    async def _run(self) -> None:
        antifraude_gateway = self.use_case.antifraude_gateway
        conta_origem = self.use_case.conta_origem
        conta_destino_id = self.use_case.conta_destino_id
        valor = self.use_case.input_dto.valor

        resultado = await antifraude_gateway.analisar_transacao(
            conta_origem_id=conta_origem.id,
            conta_destino_id=conta_destino_id,
            valor=valor,
        )

        if not resultado.aprovado:
            raise TransacaoSuspeitaException(
                f"Transação bloqueada por suspeita de fraude. "
                f"Risco: {resultado.risco.value}. Motivo: {resultado.motivo}"
            )

        # Armazena o resultado para auditoria
        self.use_case.resultado_antifraude = resultado
