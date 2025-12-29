from typing import TYPE_CHECKING

from nubank_startup.application.steps.base import BaseStep
from nubank_startup.application.use_cases.base import StopUseCaseException
from nubank_startup.domain.exceptions import TransacaoNaoEncontradaException

if TYPE_CHECKING:
    from nubank_startup.application.use_cases.estornar_transacao_use_case import (
        EstornarTransacaoUseCase,
    )


class ValidarTransacaoExistenteStep(BaseStep["EstornarTransacaoUseCase"]):
    """
    Step 1: Valida se a transação existe.
    """

    async def _run(self) -> None:
        transacao_id = self.use_case.input_dto.transacao_id

        transacao = await self.use_case._uow.transacoes.buscar_por_id(transacao_id)

        if not transacao:
            raise TransacaoNaoEncontradaException(
                f"Transação não encontrada: {transacao_id}"
            )

        # Verifica se já existe estorno para esta transação
        if await self.use_case._uow.transacoes.existe_estorno_para_transacao(transacao_id):
            raise StopUseCaseException(
                f"Já existe um estorno para a transação: {transacao_id}"
            )

        # Salva no contexto do use case
        self.use_case.transacao_original = transacao
