import asyncio
from datetime import date
from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from nubank_startup.adapters.fastapi.models.conta_model import ChavePixModel, ContaModel
from nubank_startup.adapters.fastapi.models.transacao_model import TransacaoModel
from nubank_startup.domain.entities import Conta, ContaStatus
from nubank_startup.domain.repositories import ContaRepositoryAbstract
from nubank_startup.domain.value_objects import ChavePix, Dinheiro, TipoChavePix


class SQLAlchemyContaRepository(ContaRepositoryAbstract):
    """
    Implementação SQLAlchemy do repositório de contas.

    Responsável por converter entre Domain Entity e SQLAlchemy Model.
    Usa run_in_executor para manter compatibilidade async com SQLAlchemy síncrono.
    """

    def __init__(self, session: Session) -> None:
        self._session = session

    async def buscar_por_id(self, conta_id: UUID) -> Conta | None:
        """Busca uma conta pelo ID."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._buscar_por_id_sync, conta_id)

    def _buscar_por_id_sync(self, conta_id: UUID) -> Conta | None:
        """Versão síncrona de buscar_por_id."""
        model = self._session.get(ContaModel, str(conta_id))
        if model:
            return self._to_domain(model)
        return None

    async def buscar_por_chave_pix(self, chave_pix: ChavePix) -> Conta | None:
        """Busca uma conta pela chave PIX."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._buscar_por_chave_pix_sync, chave_pix)

    def _buscar_por_chave_pix_sync(self, chave_pix: ChavePix) -> Conta | None:
        """Versão síncrona de buscar_por_chave_pix."""
        stmt = (
            select(ChavePixModel)
            .where(ChavePixModel.valor == chave_pix.valor)
        )
        chave_model = self._session.execute(stmt).scalar_one_or_none()

        if chave_model:
            conta_model = self._session.get(ContaModel, chave_model.conta_id)
            if conta_model:
                return self._to_domain(conta_model)
        return None

    async def salvar(self, conta: Conta) -> Conta:
        """Salva ou atualiza uma conta."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._salvar_sync, conta)

    def _salvar_sync(self, conta: Conta) -> Conta:
        """Versão síncrona de salvar."""
        model = self._session.get(ContaModel, str(conta.id))

        if model:
            # Update
            model.numero = conta.numero
            model.agencia = conta.agencia
            model.usuario_id = str(conta.usuario_id)
            model.saldo = conta.saldo.valor
            model.limite_pix_diario = conta.limite_pix_diario.valor
            model.status = conta.status.value
        else:
            # Insert
            model = ContaModel(
                id=str(conta.id),
                numero=conta.numero,
                agencia=conta.agencia,
                usuario_id=str(conta.usuario_id),
                saldo=conta.saldo.valor,
                limite_pix_diario=conta.limite_pix_diario.valor,
                status=conta.status.value,
            )
            self._session.add(model)

        self._session.flush()
        return conta

    async def calcular_total_pix_dia(self, conta_id: UUID, data: date) -> Dinheiro:
        """Calcula o total de PIX enviados no dia."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, self._calcular_total_pix_dia_sync, conta_id, data
        )

    def _calcular_total_pix_dia_sync(self, conta_id: UUID, data: date) -> Dinheiro:
        """Versão síncrona de calcular_total_pix_dia."""
        stmt = (
            select(func.sum(TransacaoModel.valor))
            .where(
                TransacaoModel.conta_origem_id == str(conta_id),
                TransacaoModel.tipo == "pix_enviado",
                TransacaoModel.status == "aprovada",
                func.date(TransacaoModel.data_criacao) == data,
            )
        )
        total = self._session.execute(stmt).scalar() or Decimal("0")
        return Dinheiro(valor=total)

    async def listar(self, skip: int = 0, limit: int = 100) -> list[Conta]:
        """Lista contas com paginação."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._listar_sync, skip, limit)

    def _listar_sync(self, skip: int, limit: int) -> list[Conta]:
        """Versão síncrona de listar."""
        stmt = (
            select(ContaModel)
            .order_by(ContaModel.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        models = self._session.execute(stmt).scalars().all()
        return [self._to_domain(m) for m in models]

    async def contar_total(self) -> int:
        """Conta o total de contas."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._contar_total_sync)

    def _contar_total_sync(self) -> int:
        """Versão síncrona de contar_total."""
        stmt = select(func.count()).select_from(ContaModel)
        return self._session.execute(stmt).scalar() or 0

    async def buscar_chave_pix(self, conta_id: UUID) -> str | None:
        """Busca a primeira chave PIX de uma conta."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._buscar_chave_pix_sync, conta_id)

    def _buscar_chave_pix_sync(self, conta_id: UUID) -> str | None:
        """Versão síncrona de buscar_chave_pix."""
        stmt = select(ChavePixModel).where(ChavePixModel.conta_id == str(conta_id)).limit(1)
        chave = self._session.execute(stmt).scalar_one_or_none()
        return chave.valor if chave else None

    async def salvar_chave_pix(self, conta_id: UUID, chave_pix: str, tipo: str) -> None:
        """Salva uma chave PIX para uma conta."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, self._salvar_chave_pix_sync, conta_id, chave_pix, tipo
        )

    def _salvar_chave_pix_sync(self, conta_id: UUID, chave_pix: str, tipo: str) -> None:
        """Versão síncrona de salvar_chave_pix."""
        from uuid import uuid4
        from datetime import datetime

        chave_model = ChavePixModel(
            id=str(uuid4()),
            conta_id=str(conta_id),
            valor=chave_pix,
            tipo=tipo,
            created_at=datetime.now(),
        )
        self._session.add(chave_model)
        self._session.flush()

    def _to_domain(self, model: ContaModel) -> Conta:
        """Converte SQLAlchemy Model para Domain Entity."""
        return Conta(
            id=UUID(model.id),
            numero=model.numero,
            agencia=model.agencia,
            usuario_id=UUID(model.usuario_id),
            saldo=Dinheiro(valor=model.saldo),
            limite_pix_diario=Dinheiro(valor=model.limite_pix_diario),
            status=ContaStatus(model.status),
        )
