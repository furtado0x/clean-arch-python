from decimal import Decimal
from uuid import UUID

from nubank_startup.domain.gateways import (
    AntiFraudeGatewayAbstract,
    ResultadoAnalise,
    RiscoTransacao,
)
from nubank_startup.domain.http_client import HttpClientAbstract

from .config import GatewayConfig


class AntiFraudeHttpGateway(AntiFraudeGatewayAbstract):
    """
    Implementação do AntiFraudeGateway usando HTTP.

    Comunica com o serviço de análise de fraude via API REST.
    """

    def __init__(
        self,
        http_client: HttpClientAbstract,
        config: GatewayConfig,
    ) -> None:
        self._http_client = http_client
        self._config = config

    async def analisar_transacao(
        self,
        conta_origem_id: UUID,
        conta_destino_id: UUID,
        valor: Decimal,
    ) -> ResultadoAnalise:
        """Analisa uma transação em busca de fraude."""
        url = f"{self._config.base_url}/analise"

        payload = {
            "conta_origem_id": str(conta_origem_id),
            "conta_destino_id": str(conta_destino_id),
            "valor": str(valor),
        }

        success, data = await self._http_client.post(
            url=url,
            headers=self._config.get_headers(),
            json=payload,
            timeout=self._config.timeout,
        )

        if not success:
            # Em caso de falha, retorna análise negativa por segurança
            return ResultadoAnalise(
                aprovado=False,
                risco=RiscoTransacao.CRITICO,
                motivo="Falha na comunicação com serviço antifraude",
                score=1.0,
            )

        # ACL: Mapeia resposta da API externa para domínio
        return ResultadoAnalise(
            aprovado=data.get("aprovado", False),
            risco=RiscoTransacao(data.get("risco", "critico")),
            motivo=data.get("motivo"),
            score=float(data.get("score", 1.0)),
        )
