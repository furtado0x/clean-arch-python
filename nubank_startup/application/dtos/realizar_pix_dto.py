from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from nubank_startup.domain.value_objects import ChavePix


class RealizarPixInput(BaseModel):
    """DTO de entrada para realizar um PIX."""

    model_config = ConfigDict(frozen=True)

    conta_origem_id: UUID
    chave_pix_destino: ChavePix
    valor: Decimal = Field(gt=0)
    descricao: str | None = None


class RealizarPixOutput(BaseModel):
    """DTO de saída após realizar um PIX."""

    model_config = ConfigDict(frozen=True)

    transacao_id: UUID
    valor: str
    conta_origem_id: UUID
    conta_destino_id: UUID
    chave_pix_destino: str
    data_efetivacao: str
    descricao: str | None = None
