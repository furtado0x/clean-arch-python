from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CriarContaRequest(BaseModel):
    """Schema de entrada para criar conta."""

    model_config = ConfigDict(frozen=True)

    cpf: str = Field(min_length=11, max_length=11, pattern=r"^\d{11}$")
    nome_titular: str = Field(min_length=2, max_length=100)


class CriarContaResponse(BaseModel):
    """Schema de resposta para conta criada."""

    model_config = ConfigDict(frozen=True)

    id: UUID
    numero: str
    agencia: str
    saldo: str
    status: str
    chave_pix: str
    created_at: datetime


class ConsultarSaldoResponse(BaseModel):
    """Schema de resposta para consulta de saldo."""

    model_config = ConfigDict(frozen=True)

    conta_id: UUID
    numero: str
    saldo: str
    updated_at: datetime


class ContaItemResponse(BaseModel):
    """Schema de item para listagem de contas."""

    model_config = ConfigDict(frozen=True)

    id: UUID
    numero: str
    agencia: str
    saldo: str
    status: str
    chave_pix: str | None
    created_at: datetime


class ListarContasResponse(BaseModel):
    """Schema de resposta para listagem de contas."""

    model_config = ConfigDict(frozen=True)

    contas: list[ContaItemResponse]
    total: int
