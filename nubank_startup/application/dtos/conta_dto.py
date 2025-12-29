from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CriarContaInput(BaseModel):
    """DTO de entrada para criar uma conta."""

    model_config = ConfigDict(frozen=True)

    cpf: str = Field(min_length=11, max_length=11)
    nome_titular: str = Field(min_length=2, max_length=100)


class CriarContaOutput(BaseModel):
    """DTO de saída após criar uma conta."""

    model_config = ConfigDict(frozen=True)

    id: UUID
    numero: str
    agencia: str
    saldo: str
    status: str
    chave_pix: str
    created_at: datetime


class ConsultarSaldoInput(BaseModel):
    """DTO de entrada para consultar saldo."""

    model_config = ConfigDict(frozen=True)

    conta_id: UUID


class ConsultarSaldoOutput(BaseModel):
    """DTO de saída para consulta de saldo."""

    model_config = ConfigDict(frozen=True)

    conta_id: UUID
    numero: str
    saldo: str
    updated_at: datetime


class ListarContasInput(BaseModel):
    """DTO de entrada para listar contas."""

    model_config = ConfigDict(frozen=True)

    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=100, ge=1, le=1000)


class ContaResumo(BaseModel):
    """DTO de resumo de uma conta para listagem."""

    model_config = ConfigDict(frozen=True)

    id: UUID
    numero: str
    agencia: str
    saldo: str
    status: str
    chave_pix: str | None
    created_at: datetime


class ListarContasOutput(BaseModel):
    """DTO de saída para listagem de contas."""

    model_config = ConfigDict(frozen=True)

    contas: list[ContaResumo]
    total: int
