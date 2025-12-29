from typing import TYPE_CHECKING
from uuid import uuid4

from nubank_startup.application.steps.base import BaseStep
from nubank_startup.domain.entities import Transacao
from nubank_startup.domain.exceptions import ContaNaoEncontradaException
from nubank_startup.domain.value_objects import Dinheiro

if TYPE_CHECKING:
    from nubank_startup.application.use_cases.realizar_pix_use_case import RealizarPixUseCase


class ExecutarTransferenciaStep(BaseStep["RealizarPixUseCase"]):
    """
    Step 6: Executa a transferência PIX (debita origem, credita destino).
    """

    async def _run(self) -> None:
        input_dto = self.use_case.input_dto

        conta_origem = self.use_case.conta_origem
        conta_destino_id = self.use_case.conta_destino_id
        valor = Dinheiro(valor=input_dto.valor)

        # Busca a conta destino
        conta_destino = await self.use_case._uow.contas.buscar_por_id(conta_destino_id)

        if not conta_destino:
            raise ContaNaoEncontradaException(
                f"Conta de destino não encontrada: {conta_destino_id}"
            )

        # Cria a transação
        transacao = Transacao.criar_pix(
            id=uuid4(),
            valor=valor,
            conta_origem_id=conta_origem.id,
            conta_destino_id=conta_destino.id,
            chave_pix_destino=input_dto.chave_pix_destino,
            descricao=input_dto.descricao,
        )

        # Executa as operações na entidade (regras de negócio)
        conta_origem.debitar(valor)
        conta_destino.creditar(valor)

        # Aprova a transação
        transacao.aprovar()

        # Persiste as alterações
        await self.use_case._uow.contas.salvar(conta_origem)
        await self.use_case._uow.contas.salvar(conta_destino)
        await self.use_case._uow.transacoes.salvar(transacao)

        # Salva no contexto do use case
        self.use_case.transacao = transacao
        self.use_case.conta_destino = conta_destino
