from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from uuid import UUID


class RiscoTransacao(str, Enum):
    BAIXO = "baixo"
    MEDIO = "medio"
    ALTO = "alto"
    CRITICO = "critico"


@dataclass(frozen=True)
class ResultadoAnalise:
    """Resultado da análise de fraude."""

    aprovado: bool
    risco: RiscoTransacao
    motivo: str | None = None
    score: float = 0.0


class AntiFraudeGatewayAbstract(ABC):
    """Interface para o serviço de análise de fraude."""

    @abstractmethod
    async def analisar_transacao(
        self,
        conta_origem_id: UUID,
        conta_destino_id: UUID,
        valor: Decimal,
    ) -> ResultadoAnalise:
        """Analisa uma transação em busca de fraude."""
        ...
