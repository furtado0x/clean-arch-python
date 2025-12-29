from uuid import UUID

from nubank_startup.domain.gateways import BacenGatewayAbstract
from nubank_startup.domain.http_client import HttpClientAbstract
from nubank_startup.domain.value_objects import ChavePix

from .config import GatewayConfig


class BacenHttpGateway(BacenGatewayAbstract):
    """
    Implementação do BacenGateway usando HTTP.

    Comunica com a API do DICT do Banco Central para validar chaves PIX.
    """

    def __init__(
        self,
        http_client: HttpClientAbstract,
        config: GatewayConfig,
    ) -> None:
        self._http_client = http_client
        self._config = config

    async def validar_chave_pix(self, chave: ChavePix) -> bool:
        """Valida se a chave PIX existe no DICT do BACEN."""
        url = f"{self._config.base_url}/chaves/{chave.valor}/validar"

        success, data = await self._http_client.get(
            url=url,
            headers=self._config.get_headers(),
            timeout=self._config.timeout,
        )

        if not success:
            return False

        return data.get("valida", False)

    async def buscar_conta_por_chave(self, chave: ChavePix) -> UUID | None:
        """Busca o ID da conta associada à chave PIX no BACEN."""
        url = f"{self._config.base_url}/chaves/{chave.valor}"

        success, data = await self._http_client.get(
            url=url,
            headers=self._config.get_headers(),
            timeout=self._config.timeout,
        )

        if not success:
            return None

        conta_id = data.get("conta_id")
        return UUID(conta_id) if conta_id else None
