from dataclasses import dataclass, field
from datetime import datetime

from nubank_startup.application.dtos import ContaResumo, ListarContasInput, ListarContasOutput
from nubank_startup.application.use_cases.base import BaseUseCase
from nubank_startup.domain.unit_of_work import UnitOfWorkAbstract


@dataclass
class ListarContasUseCase(BaseUseCase):
    """
    Use Case para listar todas as contas com paginação.
    """

    # Dependências injetadas
    _uow: UnitOfWorkAbstract

    # Input
    input_dto: ListarContasInput

    # Output
    output_dto: ListarContasOutput | None = field(init=False, default=None)

    def __post_init__(self) -> None:
        super().__init__(steps=[])

    async def run(self) -> None:
        """Executa a listagem de contas."""
        async with self._uow:
            contas = await self._uow.contas.listar(
                skip=self.input_dto.skip,
                limit=self.input_dto.limit,
            )
            total = await self._uow.contas.contar_total()

            # Monta a lista de resumos
            contas_resumo = []
            for conta in contas:
                chave_pix = await self._uow.contas.buscar_chave_pix(conta.id)
                contas_resumo.append(
                    ContaResumo(
                        id=conta.id,
                        numero=conta.numero,
                        agencia=conta.agencia,
                        saldo=str(conta.saldo),
                        status=conta.status.value,
                        chave_pix=chave_pix,
                        created_at=datetime.now(),
                    )
                )

            self.output_dto = ListarContasOutput(
                contas=contas_resumo,
                total=total,
            )
