import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from nubank_startup.adapters.fastapi.models.base import Base


class TransacaoModel(Base):
    """
    Model SQLAlchemy para persistência de Transação.

    Este é um modelo anêmico - apenas dados, sem lógica de negócio.
    """

    __tablename__ = "transacoes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tipo: Mapped[str] = mapped_column(String(20), nullable=False)
    valor: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    descricao: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="pendente")

    conta_origem_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    conta_destino_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    chave_pix_destino: Mapped[str] = mapped_column(String(255), nullable=False)
    tipo_chave_pix: Mapped[str] = mapped_column(String(20), nullable=False)

    data_criacao: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    data_efetivacao: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    transacao_original_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("transacoes.id"),
        nullable=True,
    )

    # Relacionamentos
    transacao_original: Mapped["TransacaoModel | None"] = relationship(
        "TransacaoModel",
        remote_side="TransacaoModel.id",
        backref="estornos",
    )

    __table_args__ = (
        Index("ix_transacoes_conta_origem_data", "conta_origem_id", "data_criacao"),
        Index("ix_transacoes_conta_destino_data", "conta_destino_id", "data_criacao"),
        Index("ix_transacoes_status", "status"),
    )

    def __repr__(self) -> str:
        return f"<Transacao {self.tipo} - R$ {self.valor} - {self.status}>"
