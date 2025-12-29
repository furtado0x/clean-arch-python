from decimal import Decimal
from uuid import UUID

from nubank_startup.domain.gateways import AntiFraudeGatewayAbstract, ResultadoAnalise, RiscoTransacao


class AntiFraudeGatewayMock(AntiFraudeGatewayAbstract):
    """
    Implementação mock do serviço de antifraude para desenvolvimento/testes.

    Em produção, isso faria chamadas para um serviço de ML/regras de fraude.
    """

    # Limite para considerar transação de alto valor (suspeita)
    LIMITE_ALTO_VALOR = Decimal("10000.00")

    # Limite para bloquear automaticamente
    LIMITE_BLOQUEIO = Decimal("50000.00")

    async def analisar_transacao(
        self,
        conta_origem_id: UUID,
        conta_destino_id: UUID,
        valor: Decimal,
    ) -> ResultadoAnalise:
        """Analisa uma transação em busca de fraude."""

        # Regra simples: valores muito altos são bloqueados
        if valor >= self.LIMITE_BLOQUEIO:
            return ResultadoAnalise(
                aprovado=False,
                risco=RiscoTransacao.CRITICO,
                motivo=f"Valor acima do limite permitido: R$ {valor:,.2f}",
                score=0.95,
            )

        # Valores altos mas não bloqueados
        if valor >= self.LIMITE_ALTO_VALOR:
            return ResultadoAnalise(
                aprovado=True,
                risco=RiscoTransacao.MEDIO,
                motivo="Transação de alto valor - monitoramento ativo",
                score=0.6,
            )

        # Transação normal
        return ResultadoAnalise(
            aprovado=True,
            risco=RiscoTransacao.BAIXO,
            motivo=None,
            score=0.1,
        )
