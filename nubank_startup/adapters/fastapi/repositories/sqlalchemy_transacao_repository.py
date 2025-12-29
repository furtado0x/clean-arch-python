import asyncio
from functools import partial
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from nubank_startup.adapters.fastapi.models.transacao_model import TransacaoModel
from nubank_startup.domain.entities import StatusTransacao, TipoTransacao, Transacao
from nubank_startup.domain.repositories import TransacaoRepositoryAbstract
from nubank_startup.domain.value_objects import ChavePix, Dinheiro, TipoChavePix


class SQLAlchemyTransacaoRepository(TransacaoRepositoryAbstract):
    """
    Implementação SQLAlchemy do repositório de transações.

    Responsável por converter entre Domain Entity e SQLAlchemy Model.
    Usa run_in_executor para manter compatibilidade async com SQLAlchemy síncrono.
    """

    def __init__(self, session: Session) -> None:
        self._session = session

    async def buscar_por_id(self, transacao_id: UUID) -> Transacao | None:
        """Busca uma transação pelo ID."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._buscar_por_id_sync, transacao_id)

    def _buscar_por_id_sync(self, transacao_id: UUID) -> Transacao | None:
        """Versão síncrona de buscar_por_id."""
        model = self._session.get(TransacaoModel, str(transacao_id))
        if model:
            return self._to_domain(model)
        return None

    async def salvar(self, transacao: Transacao) -> Transacao:
        """Salva ou atualiza uma transação."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._salvar_sync, transacao)

    def _salvar_sync(self, transacao: Transacao) -> Transacao:
        """Versão síncrona de salvar."""
        model = self._session.get(TransacaoModel, str(transacao.id))

        if model:
            # Update
            model.tipo = transacao.tipo.value
            model.valor = transacao.valor.valor
            model.descricao = transacao.descricao
            model.status = transacao.status.value
            model.conta_origem_id = str(transacao.conta_origem_id)
            model.conta_destino_id = str(transacao.conta_destino_id)
            model.chave_pix_destino = transacao.chave_pix_destino.valor
            model.tipo_chave_pix = transacao.chave_pix_destino.tipo.value
            model.data_efetivacao = transacao.data_efetivacao
            model.transacao_original_id = (
                str(transacao.transacao_original_id)
                if transacao.transacao_original_id
                else None
            )
        else:
            # Insert
            model = TransacaoModel(
                id=str(transacao.id),
                tipo=transacao.tipo.value,
                valor=transacao.valor.valor,
                descricao=transacao.descricao,
                status=transacao.status.value,
                conta_origem_id=str(transacao.conta_origem_id),
                conta_destino_id=str(transacao.conta_destino_id),
                chave_pix_destino=transacao.chave_pix_destino.valor,
                tipo_chave_pix=transacao.chave_pix_destino.tipo.value,
                data_criacao=transacao.data_criacao,
                data_efetivacao=transacao.data_efetivacao,
                transacao_original_id=(
                    str(transacao.transacao_original_id)
                    if transacao.transacao_original_id
                    else None
                ),
            )
            self._session.add(model)

        self._session.flush()
        return transacao

    async def existe_estorno_para_transacao(self, transacao_original_id: UUID) -> bool:
        """Verifica se já existe um estorno para a transação."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, self._existe_estorno_para_transacao_sync, transacao_original_id
        )

    def _existe_estorno_para_transacao_sync(self, transacao_original_id: UUID) -> bool:
        """Versão síncrona de existe_estorno_para_transacao."""
        stmt = (
            select(TransacaoModel)
            .where(
                TransacaoModel.tipo == "estorno",
                TransacaoModel.transacao_original_id == str(transacao_original_id),
            )
        )
        result = self._session.execute(stmt).scalar_one_or_none()
        return result is not None

    def _to_domain(self, model: TransacaoModel) -> Transacao:
        """Converte SQLAlchemy Model para Domain Entity."""
        return Transacao(
            id=UUID(model.id),
            tipo=TipoTransacao(model.tipo),
            valor=Dinheiro(valor=model.valor),
            descricao=model.descricao,
            status=StatusTransacao(model.status),
            conta_origem_id=UUID(model.conta_origem_id),
            conta_destino_id=UUID(model.conta_destino_id),
            chave_pix_destino=ChavePix(
                valor=model.chave_pix_destino,
                tipo=TipoChavePix(model.tipo_chave_pix),
            ),
            data_criacao=model.data_criacao,
            data_efetivacao=model.data_efetivacao,
            transacao_original_id=(
                UUID(model.transacao_original_id)
                if model.transacao_original_id
                else None
            ),
        )
