from typing import TYPE_CHECKING

from nubank_startup.application.steps.base import BaseStep
from nubank_startup.domain.exceptions import ContaNaoEncontradaException, SaldoInsuficienteException

if TYPE_CHECKING:
    from nubank_startup.application.use_cases.estornar_transacao_use_case import (
        EstornarTransacaoUseCase,
    )


class VerificarSaldoDestinoStep(BaseStep["EstornarTransacaoUseCase"]):
    """
    Step 3: Verifica se a conta destino (que vai devolver) tem saldo suficiente.
    """

    async def _run(self) -> None:
        transacao = self.use_case.transacao_original

        # No estorno, quem recebeu vai devolver
        conta_destino = await self.use_case._uow.contas.buscar_por_id(transacao.conta_destino_id)

        if not conta_destino:
            raise ContaNaoEncontradaException(
                f"Conta de destino não encontrada: {transacao.conta_destino_id}"
            )

        # Verifica se tem saldo para devolver
        if not conta_destino.saldo.eh_suficiente_para(transacao.valor):
            raise SaldoInsuficienteException(
                f"Conta destino não tem saldo suficiente para estorno. "
                f"Saldo: {conta_destino.saldo}, Valor do estorno: {transacao.valor}"
            )

        # A conta origem vai receber o estorno
        conta_origem = await self.use_case._uow.contas.buscar_por_id(transacao.conta_origem_id)

        if not conta_origem:
            raise ContaNaoEncontradaException(
                f"Conta de origem não encontrada: {transacao.conta_origem_id}"
            )

        # Salva no contexto
        self.use_case.conta_origem = conta_origem
        self.use_case.conta_destino = conta_destino
