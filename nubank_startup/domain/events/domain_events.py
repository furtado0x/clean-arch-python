from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TipoEvento(str, Enum):
    PIX_REALIZADO = "pix_realizado"
    PIX_RECEBIDO = "pix_recebido"
    TRANSACAO_ESTORNADA = "transacao_estornada"
    ESTORNO_RECEBIDO = "estorno_recebido"


class DomainEvent(BaseModel):
    """Evento base do domínio."""

    model_config = ConfigDict(frozen=True)

    evento_id: UUID
    ocorrido_em: datetime = Field(default_factory=datetime.now)
    tipo: TipoEvento


class PixRealizadoEvent(DomainEvent):
    """Evento emitido quando um PIX é realizado com sucesso."""

    tipo: TipoEvento = TipoEvento.PIX_REALIZADO

    transacao_id: UUID
    conta_origem_id: UUID
    conta_destino_id: UUID
    valor: str  # String para serialização
    chave_pix_destino: str


class PixRecebidoEvent(DomainEvent):
    """Evento emitido quando um PIX é recebido."""

    tipo: TipoEvento = TipoEvento.PIX_RECEBIDO

    transacao_id: UUID
    conta_origem_id: UUID
    conta_destino_id: UUID
    valor: str
    chave_pix_destino: str


class TransacaoEstornadaEvent(DomainEvent):
    """Evento emitido quando uma transação é estornada."""

    tipo: TipoEvento = TipoEvento.TRANSACAO_ESTORNADA

    transacao_original_id: UUID
    transacao_estorno_id: UUID
    conta_origem_id: UUID
    conta_destino_id: UUID
    valor: str
    motivo: str | None = None


class EstornoRecebidoEvent(DomainEvent):
    """Evento emitido quando um estorno é recebido."""

    tipo: TipoEvento = TipoEvento.ESTORNO_RECEBIDO

    transacao_original_id: UUID
    transacao_estorno_id: UUID
    conta_destino_id: UUID
    valor: str
