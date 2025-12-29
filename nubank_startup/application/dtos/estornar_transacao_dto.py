from uuid import UUID

from pydantic import BaseModel, ConfigDict


class EstornarTransacaoInput(BaseModel):
    """DTO de entrada para estornar uma transação."""

    model_config = ConfigDict(frozen=True)

    transacao_id: UUID
    motivo: str | None = None


class EstornarTransacaoOutput(BaseModel):
    """DTO de saída após estornar uma transação."""

    model_config = ConfigDict(frozen=True)

    transacao_estorno_id: UUID
    transacao_original_id: UUID
    valor: str
    conta_origem_id: UUID
    conta_destino_id: UUID
    data_estorno: str
    motivo: str | None = None
