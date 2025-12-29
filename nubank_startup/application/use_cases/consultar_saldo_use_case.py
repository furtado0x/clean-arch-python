from dataclasses import dataclass, field
from datetime import datetime

from nubank_startup.application.dtos import ConsultarSaldoInput, ConsultarSaldoOutput
from nubank_startup.application.use_cases.base import BaseUseCase
from nubank_startup.domain.exceptions import ContaNaoEncontradaException
from nubank_startup.domain.unit_of_work import UnitOfWorkAbstract


@dataclass
class ConsultarSaldoUseCase(BaseUseCase):
    """
    Use Case para consultar o saldo de uma conta.
    """

    # Dependências injetadas
    _uow: UnitOfWorkAbstract

    # Input
    input_dto: ConsultarSaldoInput

    # Output
    output_dto: ConsultarSaldoOutput | None = field(init=False, default=None)

    def __post_init__(self) -> None:
        super().__init__(steps=[])

    async def run(self) -> None:
        """Executa a consulta de saldo."""
        async with self._uow:
            conta = await self._uow.contas.buscar_por_id(self.input_dto.conta_id)

            if not conta:
                raise ContaNaoEncontradaException(
                    f"Conta não encontrada: {self.input_dto.conta_id}"
                )

            self.output_dto = ConsultarSaldoOutput(
                conta_id=conta.id,
                numero=conta.numero,
                saldo=str(conta.saldo),
                updated_at=datetime.now(),
            )
