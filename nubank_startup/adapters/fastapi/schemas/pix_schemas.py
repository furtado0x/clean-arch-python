from decimal import Decimal
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TipoChavePixSchema(str, Enum):
    CPF = "cpf"
    EMAIL = "email"
    TELEFONE = "telefone"
    ALEATORIA = "aleatoria"


class RealizarPixRequest(BaseModel):
    """Schema de entrada para realizar PIX."""

    model_config = ConfigDict(frozen=True)

    conta_origem_id: UUID
    chave_pix_destino: str
    tipo_chave_pix: TipoChavePixSchema
    valor: Decimal = Field(gt=0)
    descricao: str | None = None


class RealizarPixResponse(BaseModel):
    """Schema de resposta para PIX realizado."""

    model_config = ConfigDict(frozen=True)

    transacao_id: UUID
    valor: str
    conta_origem_id: UUID
    conta_destino_id: UUID
    chave_pix_destino: str
    data_efetivacao: str
    descricao: str | None = None


class EstornarTransacaoRequest(BaseModel):
    """Schema de entrada para estornar transação."""

    model_config = ConfigDict(frozen=True)

    transacao_id: UUID
    motivo: str | None = None


class EstornarTransacaoResponse(BaseModel):
    """Schema de resposta para estorno realizado."""

    model_config = ConfigDict(frozen=True)

    transacao_estorno_id: UUID
    transacao_original_id: UUID
    valor: str
    conta_origem_id: UUID
    conta_destino_id: UUID
    data_estorno: str
    motivo: str | None = None


class ErrorResponse(BaseModel):
    """Schema de resposta de erro."""

    detail: str
