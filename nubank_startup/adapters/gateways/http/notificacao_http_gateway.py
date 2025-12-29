from uuid import UUID

from nubank_startup.domain.gateways import NotificacaoGatewayAbstract
from nubank_startup.domain.http_client import HttpClientAbstract

from .config import GatewayConfig


class NotificacaoHttpGateway(NotificacaoGatewayAbstract):
    """
    Implementação do NotificacaoGateway usando HTTP.

    Comunica com o serviço de notificações (push, SMS, email) via API REST.
    """

    def __init__(
        self,
        http_client: HttpClientAbstract,
        config: GatewayConfig,
    ) -> None:
        self._http_client = http_client
        self._config = config

    async def notificar_pix_recebido(
        self,
        conta_id: UUID,
        valor: str,
        nome_pagador: str,
    ) -> bool:
        """Notifica o destinatário sobre um PIX recebido."""
        url = f"{self._config.base_url}/pix/recebido"

        payload = {
            "conta_id": str(conta_id),
            "valor": valor,
            "nome_pagador": nome_pagador,
        }

        success, _ = await self._http_client.post(
            url=url,
            headers=self._config.get_headers(),
            json=payload,
            timeout=self._config.timeout,
        )

        return success

    async def notificar_pix_enviado(
        self,
        conta_id: UUID,
        valor: str,
        nome_destinatario: str,
    ) -> bool:
        """Notifica o pagador sobre um PIX enviado."""
        url = f"{self._config.base_url}/pix/enviado"

        payload = {
            "conta_id": str(conta_id),
            "valor": valor,
            "nome_destinatario": nome_destinatario,
        }

        success, _ = await self._http_client.post(
            url=url,
            headers=self._config.get_headers(),
            json=payload,
            timeout=self._config.timeout,
        )

        return success

    async def notificar_estorno_realizado(
        self,
        conta_id: UUID,
        valor: str,
        transacao_id: UUID,
    ) -> bool:
        """Notifica sobre um estorno realizado."""
        url = f"{self._config.base_url}/estorno/realizado"

        payload = {
            "conta_id": str(conta_id),
            "valor": valor,
            "transacao_id": str(transacao_id),
        }

        success, _ = await self._http_client.post(
            url=url,
            headers=self._config.get_headers(),
            json=payload,
            timeout=self._config.timeout,
        )

        return success

    async def notificar_estorno_recebido(
        self,
        conta_id: UUID,
        valor: str,
        transacao_id: UUID,
    ) -> bool:
        """Notifica sobre um estorno recebido."""
        url = f"{self._config.base_url}/estorno/recebido"

        payload = {
            "conta_id": str(conta_id),
            "valor": valor,
            "transacao_id": str(transacao_id),
        }

        success, _ = await self._http_client.post(
            url=url,
            headers=self._config.get_headers(),
            json=payload,
            timeout=self._config.timeout,
        )

        return success
