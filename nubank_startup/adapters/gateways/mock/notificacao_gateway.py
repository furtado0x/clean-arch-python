from uuid import UUID

from nubank_startup.domain.gateways import NotificacaoGatewayAbstract


class NotificacaoGatewayMock(NotificacaoGatewayAbstract):
    """
    Implementação mock do serviço de notificações para desenvolvimento/testes.

    Em produção, isso faria chamadas para serviços de push notification, SMS, email.
    """

    def __init__(self) -> None:
        # Armazena notificações enviadas para verificação em testes
        self._notificacoes: list[dict] = []

    async def notificar_pix_recebido(
        self,
        conta_id: UUID,
        valor: str,
        nome_pagador: str,
    ) -> bool:
        """Notifica o destinatário sobre um PIX recebido."""
        self._notificacoes.append({
            "tipo": "pix_recebido",
            "conta_id": str(conta_id),
            "valor": valor,
            "nome_pagador": nome_pagador,
        })
        print(f"📲 Notificação: Você recebeu um PIX de {valor} de {nome_pagador}")
        return True

    async def notificar_pix_enviado(
        self,
        conta_id: UUID,
        valor: str,
        nome_destinatario: str,
    ) -> bool:
        """Notifica o pagador sobre um PIX enviado."""
        self._notificacoes.append({
            "tipo": "pix_enviado",
            "conta_id": str(conta_id),
            "valor": valor,
            "nome_destinatario": nome_destinatario,
        })
        print(f"📲 Notificação: PIX de {valor} enviado para {nome_destinatario}")
        return True

    async def notificar_estorno_realizado(
        self,
        conta_id: UUID,
        valor: str,
        transacao_id: UUID,
    ) -> bool:
        """Notifica sobre um estorno realizado."""
        self._notificacoes.append({
            "tipo": "estorno_realizado",
            "conta_id": str(conta_id),
            "valor": valor,
            "transacao_id": str(transacao_id),
        })
        print(f"📲 Notificação: Estorno de {valor} realizado com sucesso")
        return True

    async def notificar_estorno_recebido(
        self,
        conta_id: UUID,
        valor: str,
        transacao_id: UUID,
    ) -> bool:
        """Notifica sobre um estorno recebido."""
        self._notificacoes.append({
            "tipo": "estorno_recebido",
            "conta_id": str(conta_id),
            "valor": valor,
            "transacao_id": str(transacao_id),
        })
        print(f"📲 Notificação: Um PIX de {valor} foi estornado da sua conta")
        return True

    def get_notificacoes(self) -> list[dict]:
        """Retorna as notificações enviadas (para testes)."""
        return self._notificacoes.copy()

    def limpar_notificacoes(self) -> None:
        """Limpa as notificações (para testes)."""
        self._notificacoes.clear()
