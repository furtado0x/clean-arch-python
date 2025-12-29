from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from nubank_startup.domain.value_objects import Dinheiro


class ContaStatus(str, Enum):
    ATIVA = "ativa"
    BLOQUEADA = "bloqueada"
    ENCERRADA = "encerrada"


class Conta(BaseModel):
    """Entidade que representa uma conta bancária com regras de negócio."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    numero: str
    agencia: str = Field(default="0001")
    usuario_id: UUID
    saldo: Dinheiro
    limite_pix_diario: Dinheiro
    status: ContaStatus = ContaStatus.ATIVA

    def esta_ativa(self) -> bool:
        return self.status == ContaStatus.ATIVA

    def debitar(self, valor: Dinheiro) -> None:
        """Debita um valor da conta, aplicando regras de negócio."""
        from nubank_startup.domain.exceptions import ContaBloqueadaException, SaldoInsuficienteException

        if not self.esta_ativa():
            raise ContaBloqueadaException(
                f"Conta {self.numero} está {self.status.value}"
            )

        if not self.saldo.eh_suficiente_para(valor):
            raise SaldoInsuficienteException(
                f"Saldo insuficiente. Disponível: {self.saldo}, Necessário: {valor}"
            )

        self.saldo = self.saldo - valor

    def creditar(self, valor: Dinheiro) -> None:
        """Credita um valor na conta."""
        from nubank_startup.domain.exceptions import ContaBloqueadaException

        if not self.esta_ativa():
            raise ContaBloqueadaException(
                f"Conta {self.numero} está {self.status.value}"
            )

        self.saldo = self.saldo + valor

    def verificar_limite_diario(self, valor: Dinheiro, total_usado_hoje: Dinheiro) -> None:
        """Verifica se o valor ultrapassa o limite diário de PIX."""
        from nubank_startup.domain.exceptions import LimiteDiarioExcedidoException

        novo_total = total_usado_hoje + valor

        if novo_total > self.limite_pix_diario:
            disponivel = self.limite_pix_diario - total_usado_hoje
            raise LimiteDiarioExcedidoException(
                f"Limite diário excedido. Disponível: {disponivel}, Solicitado: {valor}"
            )

    def bloquear(self) -> None:
        """Bloqueia a conta."""
        self.status = ContaStatus.BLOQUEADA

    def desbloquear(self) -> None:
        """Desbloqueia a conta se não estiver encerrada."""
        from nubank_startup.domain.exceptions import ContaEncerradaException

        if self.status == ContaStatus.ENCERRADA:
            raise ContaEncerradaException("Conta encerrada não pode ser desbloqueada")

        self.status = ContaStatus.ATIVA

    def __eq__(self, outro: object) -> bool:
        if isinstance(outro, Conta):
            return self.id == outro.id
        return False

    def __hash__(self) -> int:
        return hash(self.id)
