from typing import TYPE_CHECKING
from uuid import uuid4

from nubank_startup.application.steps.base import BaseStep
from nubank_startup.domain.entities import Transacao

if TYPE_CHECKING:
    from nubank_startup.application.use_cases.estornar_transacao_use_case import (
        EstornarTransacaoUseCase,
    )


class ProcessarEstornoStep(BaseStep["EstornarTransacaoUseCase"]):
    """
    Step 4: Processa o estorno (reverte os valores entre as contas).
    """

    async def _run(self) -> None:
        transacao_original = self.use_case.transacao_original
        conta_origem = self.use_case.conta_origem  # Vai receber o estorno
        conta_destino = self.use_case.conta_destino  # Vai devolver

        # Cria a transação de estorno
        transacao_estorno = Transacao.criar_estorno(
            id=uuid4(),
            transacao_original=transacao_original,
        )

        # Reverte os valores (quem recebeu devolve, quem enviou recebe)
        conta_destino.debitar(transacao_original.valor)
        conta_origem.creditar(transacao_original.valor)

        # Marca transação original como estornada
        transacao_original.marcar_como_estornada()

        # Aprova a transação de estorno
        transacao_estorno.aprovar()

        # Persiste as alterações
        await self.use_case._uow.contas.salvar(conta_origem)
        await self.use_case._uow.contas.salvar(conta_destino)
        await self.use_case._uow.transacoes.salvar(transacao_original)
        await self.use_case._uow.transacoes.salvar(transacao_estorno)

        # Salva no contexto
        self.use_case.transacao_estorno = transacao_estorno
