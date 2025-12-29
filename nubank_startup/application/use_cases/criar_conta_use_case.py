from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from uuid import uuid4

from nubank_startup.application.dtos import CriarContaInput, CriarContaOutput
from nubank_startup.application.use_cases.base import BaseUseCase
from nubank_startup.domain.entities import Conta, ContaStatus
from nubank_startup.domain.unit_of_work import UnitOfWorkAbstract
from nubank_startup.domain.value_objects import Dinheiro


@dataclass
class CriarContaUseCase(BaseUseCase):
    """
    Use Case para criar uma nova conta bancária.

    - Gera número da conta e agência automaticamente
    - Cria uma chave PIX aleatória
    - Saldo inicial de R$ 1.000.000,00
    """

    # Dependências injetadas
    _uow: UnitOfWorkAbstract

    # Input
    input_dto: CriarContaInput

    # Output
    output_dto: CriarContaOutput | None = field(init=False, default=None)

    def __post_init__(self) -> None:
        super().__init__(steps=[])

    async def run(self) -> None:
        """Executa a criação da conta dentro de uma transação."""
        async with self._uow:
            conta_id = uuid4()
            chave_pix = str(uuid4())
            numero = self._gerar_numero_conta()
            created_at = datetime.now()
            agencia = "0001"
            saldo_inicial = Dinheiro(valor=Decimal("1000000"))

            # Cria a entidade Conta
            conta = Conta(
                id=conta_id,
                numero=numero,
                agencia=agencia,
                usuario_id=uuid4(),
                saldo=saldo_inicial,
                limite_pix_diario=Dinheiro(valor=Decimal("5000")),
                status=ContaStatus.ATIVA,
            )

            # Salva a conta
            await self._uow.contas.salvar(conta)

            # Salva a chave PIX
            await self._uow.contas.salvar_chave_pix(
                conta_id=conta_id,
                chave_pix=chave_pix,
                tipo="aleatoria",
            )

            await self._uow.commit()

            # Monta o output
            self.output_dto = CriarContaOutput(
                id=conta_id,
                numero=numero,
                agencia=agencia,
                saldo=str(saldo_inicial),
                status=ContaStatus.ATIVA.value,
                chave_pix=chave_pix,
                created_at=created_at,
            )

    def _gerar_numero_conta(self) -> str:
        """Gera um número de conta único baseado em timestamp."""
        timestamp = int(datetime.now().timestamp() * 1000) % 10_000_000
        digito = timestamp % 10
        return f"{timestamp:07d}-{digito}"
