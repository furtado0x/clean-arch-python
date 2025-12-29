from datetime import datetime, timedelta
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from nubank_startup.domain.value_objects import ChavePix, Dinheiro


class TipoTransacao(str, Enum):
    PIX_ENVIADO = "pix_enviado"
    PIX_RECEBIDO = "pix_recebido"
    ESTORNO = "estorno"


class StatusTransacao(str, Enum):
    PENDENTE = "pendente"
    APROVADA = "aprovada"
    RECUSADA = "recusada"
    ESTORNADA = "estornada"


class Transacao(BaseModel):
    """Entidade que representa uma transação PIX com regras de negócio."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tipo: TipoTransacao
    valor: Dinheiro
    descricao: str | None = None
    status: StatusTransacao = StatusTransacao.PENDENTE

    conta_origem_id: UUID
    conta_destino_id: UUID
    chave_pix_destino: ChavePix

    data_criacao: datetime = Field(default_factory=datetime.now)
    data_efetivacao: datetime | None = None

    transacao_original_id: UUID | None = None  # Para estornos

    def aprovar(self) -> None:
        """Aprova a transação."""
        from nubank_startup.domain.exceptions import TransacaoJaProcessadaException

        if self.status != StatusTransacao.PENDENTE:
            raise TransacaoJaProcessadaException(
                f"Transação já está {self.status.value}"
            )

        self.status = StatusTransacao.APROVADA
        self.data_efetivacao = datetime.now()

    def recusar(self) -> None:
        """Recusa a transação."""
        from nubank_startup.domain.exceptions import TransacaoJaProcessadaException

        if self.status != StatusTransacao.PENDENTE:
            raise TransacaoJaProcessadaException(
                f"Transação já está {self.status.value}"
            )

        self.status = StatusTransacao.RECUSADA

    def marcar_como_estornada(self) -> None:
        """Marca a transação como estornada."""
        from nubank_startup.domain.exceptions import (
            EstornoNaoPermitidoException,
            TransacaoJaProcessadaException,
        )

        if self.status == StatusTransacao.ESTORNADA:
            raise TransacaoJaProcessadaException("Transação já foi estornada")

        if self.status != StatusTransacao.APROVADA:
            raise EstornoNaoPermitidoException(
                f"Apenas transações aprovadas podem ser estornadas. Status atual: {self.status.value}"
            )

        self.status = StatusTransacao.ESTORNADA

    def pode_ser_estornada(self) -> bool:
        """Verifica se a transação pode ser estornada."""
        if self.status != StatusTransacao.APROVADA:
            return False

        if self.tipo == TipoTransacao.ESTORNO:
            return False

        return True

    def esta_dentro_do_prazo_estorno(self, dias_limite: int = 7) -> bool:
        """Verifica se a transação está dentro do prazo para estorno."""
        if not self.data_efetivacao:
            return False

        prazo_limite = self.data_efetivacao + timedelta(days=dias_limite)
        return datetime.now() <= prazo_limite

    def verificar_elegibilidade_estorno(self, dias_limite: int = 7) -> None:
        """Verifica todas as regras para estorno."""
        from nubank_startup.domain.exceptions import EstornoNaoPermitidoException

        if not self.pode_ser_estornada():
            raise EstornoNaoPermitidoException(
                f"Transação não pode ser estornada. Status: {self.status.value}, Tipo: {self.tipo.value}"
            )

        if not self.esta_dentro_do_prazo_estorno(dias_limite):
            raise EstornoNaoPermitidoException(
                f"Prazo de {dias_limite} dias para estorno expirado"
            )

    @classmethod
    def criar_pix(
        cls,
        id: UUID,
        valor: Dinheiro,
        conta_origem_id: UUID,
        conta_destino_id: UUID,
        chave_pix_destino: ChavePix,
        descricao: str | None = None,
    ) -> "Transacao":
        """Factory method para criar uma transação PIX."""
        return cls(
            id=id,
            tipo=TipoTransacao.PIX_ENVIADO,
            valor=valor,
            descricao=descricao,
            conta_origem_id=conta_origem_id,
            conta_destino_id=conta_destino_id,
            chave_pix_destino=chave_pix_destino,
        )

    @classmethod
    def criar_estorno(
        cls,
        id: UUID,
        transacao_original: "Transacao",
    ) -> "Transacao":
        """Factory method para criar um estorno."""
        return cls(
            id=id,
            tipo=TipoTransacao.ESTORNO,
            valor=transacao_original.valor,
            descricao=f"Estorno da transação {transacao_original.id}",
            conta_origem_id=transacao_original.conta_destino_id,  # Invertido
            conta_destino_id=transacao_original.conta_origem_id,  # Invertido
            chave_pix_destino=transacao_original.chave_pix_destino,
            transacao_original_id=transacao_original.id,
        )

    def __eq__(self, outro: object) -> bool:
        if isinstance(outro, Transacao):
            return self.id == outro.id
        return False

    def __hash__(self) -> int:
        return hash(self.id)
