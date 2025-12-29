from datetime import date
from decimal import Decimal
from uuid import UUID

from django.db.models import Sum

from nubank_startup.adapters.django.models.conta_model import ChavePixModel, ContaModel
from nubank_startup.adapters.django.models.transacao_model import TransacaoModel
from nubank_startup.domain.entities import Conta, ContaStatus
from nubank_startup.domain.repositories import ContaRepositoryAbstract
from nubank_startup.domain.value_objects import ChavePix, Dinheiro


class DjangoContaRepository(ContaRepositoryAbstract):
    """
    Implementação Django do repositório de contas.

    Responsável por converter entre Domain Entity e Django ORM Model.
    Usa métodos async nativos do Django 5+ (aget, aupdate_or_create, etc.).
    """

    async def buscar_por_id(self, conta_id: UUID) -> Conta | None:
        """Busca uma conta pelo ID."""
        try:
            model = await ContaModel.objects.aget(id=conta_id)
            return self._to_domain(model)
        except ContaModel.DoesNotExist:
            return None

    async def buscar_por_chave_pix(self, chave_pix: ChavePix) -> Conta | None:
        """Busca uma conta pela chave PIX."""
        try:
            chave_model = await ChavePixModel.objects.select_related("conta").aget(
                valor=chave_pix.valor
            )
            return self._to_domain(chave_model.conta)
        except ChavePixModel.DoesNotExist:
            return None

    async def salvar(self, conta: Conta) -> Conta:
        """Salva ou atualiza uma conta."""
        data = self._to_persistence(conta)
        await ContaModel.objects.aupdate_or_create(
            id=conta.id,
            defaults=data,
        )
        return conta

    async def calcular_total_pix_dia(self, conta_id: UUID, data: date) -> Dinheiro:
        """Calcula o total de PIX enviados no dia."""
        result = await TransacaoModel.objects.filter(
            conta_origem_id=conta_id,
            tipo=TransacaoModel.TipoTransacao.PIX_ENVIADO,
            status=TransacaoModel.StatusTransacao.APROVADA,
            data_criacao__date=data,
        ).aaggregate(total=Sum("valor"))
        total = result["total"] or Decimal("0")

        return Dinheiro(valor=total)

    def _to_domain(self, model: ContaModel) -> Conta:
        """Converte ORM Model para Domain Entity."""
        return Conta(
            id=model.id,
            numero=model.numero,
            agencia=model.agencia,
            usuario_id=model.usuario_id,
            saldo=Dinheiro(valor=model.saldo),
            limite_pix_diario=Dinheiro(valor=model.limite_pix_diario),
            status=ContaStatus(model.status),
        )

    async def listar(self, skip: int = 0, limit: int = 100) -> list[Conta]:
        """Lista contas com paginação."""
        models = ContaModel.objects.all().order_by("-created_at")[skip : skip + limit]
        return [self._to_domain(model) async for model in models]

    async def contar_total(self) -> int:
        """Conta o total de contas."""
        return await ContaModel.objects.acount()

    async def salvar_chave_pix(self, conta_id: UUID, chave_pix: str, tipo: str) -> None:
        """Salva uma chave PIX para uma conta."""
        await ChavePixModel.objects.acreate(
            conta_id=conta_id,
            valor=chave_pix,
            tipo=tipo,
        )

    async def buscar_chave_pix(self, conta_id: UUID) -> str | None:
        """Busca a primeira chave PIX de uma conta."""
        try:
            chave = await ChavePixModel.objects.filter(conta_id=conta_id).afirst()
            return chave.valor if chave else None
        except ChavePixModel.DoesNotExist:
            return None

    def _to_persistence(self, entity: Conta) -> dict:
        """Converte Domain Entity para dict para persistência."""
        return {
            "numero": entity.numero,
            "agencia": entity.agencia,
            "usuario_id": entity.usuario_id,
            "saldo": entity.saldo.valor,
            "limite_pix_diario": entity.limite_pix_diario.valor,
            "status": entity.status.value,
        }
