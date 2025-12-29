import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from nubank_startup.adapters.fastapi.models.base import Base


class ContaModel(Base):
    """
    Model SQLAlchemy para persistência de Conta.

    Este é um modelo anêmico - apenas dados, sem lógica de negócio.
    """

    __tablename__ = "contas"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    numero: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    agencia: Mapped[str] = mapped_column(String(10), default="0001")
    usuario_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    saldo: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=Decimal("0"))
    limite_pix_diario: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=Decimal("5000"))
    status: Mapped[str] = mapped_column(String(20), default="ativa")

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)

    # Relacionamentos
    chaves_pix: Mapped[list["ChavePixModel"]] = relationship(back_populates="conta")

    def __repr__(self) -> str:
        return f"<Conta {self.numero} - Ag {self.agencia}>"


class ChavePixModel(Base):
    """Model SQLAlchemy para chaves PIX."""

    __tablename__ = "chaves_pix"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    conta_id: Mapped[str] = mapped_column(String(36), ForeignKey("contas.id"), nullable=False)
    valor: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    tipo: Mapped[str] = mapped_column(String(20), nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # Relacionamentos
    conta: Mapped["ContaModel"] = relationship(back_populates="chaves_pix")

    def __repr__(self) -> str:
        return f"<ChavePix {self.tipo}: {self.valor}>"
