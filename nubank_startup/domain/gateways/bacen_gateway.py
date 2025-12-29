from abc import ABC, abstractmethod
from uuid import UUID

from nubank_startup.domain.value_objects import ChavePix


class BacenGatewayAbstract(ABC):
    """Interface para o serviço do Banco Central (BACEN) - Validação de chaves PIX."""

    @abstractmethod
    async def validar_chave_pix(self, chave: ChavePix) -> bool:
        """Valida se a chave PIX existe no DICT do BACEN."""
        ...

    @abstractmethod
    async def buscar_conta_por_chave(self, chave: ChavePix) -> UUID | None:
        """Busca o ID da conta associada à chave PIX no BACEN."""
        ...
