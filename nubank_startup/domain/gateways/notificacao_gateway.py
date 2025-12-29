from abc import ABC, abstractmethod
from uuid import UUID


class NotificacaoGatewayAbstract(ABC):
    """Interface para o serviço de notificações."""

    @abstractmethod
    async def notificar_pix_recebido(
        self,
        conta_id: UUID,
        valor: str,
        nome_pagador: str,
    ) -> bool:
        """Notifica o destinatário sobre um PIX recebido."""
        ...

    @abstractmethod
    async def notificar_pix_enviado(
        self,
        conta_id: UUID,
        valor: str,
        nome_destinatario: str,
    ) -> bool:
        """Notifica o pagador sobre um PIX enviado."""
        ...

    @abstractmethod
    async def notificar_estorno_realizado(
        self,
        conta_id: UUID,
        valor: str,
        transacao_id: UUID,
    ) -> bool:
        """Notifica sobre um estorno realizado."""
        ...

    @abstractmethod
    async def notificar_estorno_recebido(
        self,
        conta_id: UUID,
        valor: str,
        transacao_id: UUID,
    ) -> bool:
        """Notifica sobre um estorno recebido."""
        ...
