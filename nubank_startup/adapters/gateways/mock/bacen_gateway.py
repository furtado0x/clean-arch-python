from uuid import UUID

from nubank_startup.domain.gateways import BacenGatewayAbstract
from nubank_startup.domain.value_objects import ChavePix


class BacenGatewayMock(BacenGatewayAbstract):
    """
    Implementação mock in-memory do serviço BACEN para testes unitários.

    Em produção, isso faria chamadas HTTP para a API do DICT do Banco Central.
    Este mock guarda as chaves em memória para testes.
    """

    def __init__(self) -> None:
        self._chaves: dict[str, UUID] = {}  # chave_valor -> conta_id

    def registrar_chave(self, chave: ChavePix, conta_id: UUID) -> None:
        """Registra uma chave PIX em memória."""
        self._chaves[chave.valor] = conta_id

    async def validar_chave_pix(self, chave: ChavePix) -> bool:
        """Valida se a chave PIX existe em memória."""
        return chave.valor in self._chaves

    async def buscar_conta_por_chave(self, chave: ChavePix) -> UUID | None:
        """Busca o ID da conta associada à chave PIX em memória."""
        return self._chaves.get(chave.valor)
