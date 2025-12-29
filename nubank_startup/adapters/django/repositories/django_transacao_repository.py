from uuid import UUID

from nubank_startup.adapters.django.models.transacao_model import TransacaoModel
from nubank_startup.domain.entities import StatusTransacao, TipoTransacao, Transacao
from nubank_startup.domain.repositories import TransacaoRepositoryAbstract
from nubank_startup.domain.value_objects import ChavePix, Dinheiro, TipoChavePix


class DjangoTransacaoRepository(TransacaoRepositoryAbstract):
    """
    Implementação Django do repositório de transações.

    Responsável por converter entre Domain Entity e Django ORM Model.
    Usa métodos async nativos do Django 5+ (aget, aupdate_or_create, etc.).
    """

    async def buscar_por_id(self, transacao_id: UUID) -> Transacao | None:
        """Busca uma transação pelo ID."""
        try:
            model = await TransacaoModel.objects.aget(id=transacao_id)
            return self._to_domain(model)
        except TransacaoModel.DoesNotExist:
            return None

    async def salvar(self, transacao: Transacao) -> Transacao:
        """Salva ou atualiza uma transação."""
        data = self._to_persistence(transacao)
        await TransacaoModel.objects.aupdate_or_create(
            id=transacao.id,
            defaults=data,
        )
        return transacao

    async def existe_estorno_para_transacao(self, transacao_original_id: UUID) -> bool:
        """Verifica se já existe um estorno para a transação."""
        return await TransacaoModel.objects.filter(
            tipo=TransacaoModel.TipoTransacao.ESTORNO,
            transacao_original_id=transacao_original_id,
        ).aexists()

    def _to_domain(self, model: TransacaoModel) -> Transacao:
        """Converte ORM Model para Domain Entity."""
        return Transacao(
            id=model.id,
            tipo=TipoTransacao(model.tipo),
            valor=Dinheiro(valor=model.valor),
            descricao=model.descricao,
            status=StatusTransacao(model.status),
            conta_origem_id=model.conta_origem_id,
            conta_destino_id=model.conta_destino_id,
            chave_pix_destino=ChavePix(
                valor=model.chave_pix_destino,
                tipo=TipoChavePix(model.tipo_chave_pix),
            ),
            data_criacao=model.data_criacao,
            data_efetivacao=model.data_efetivacao,
            transacao_original_id=model.transacao_original_id,
        )

    def _to_persistence(self, entity: Transacao) -> dict:
        """Converte Domain Entity para dict para persistência."""
        return {
            "tipo": entity.tipo.value,
            "valor": entity.valor.valor,
            "descricao": entity.descricao,
            "status": entity.status.value,
            "conta_origem_id": entity.conta_origem_id,
            "conta_destino_id": entity.conta_destino_id,
            "chave_pix_destino": entity.chave_pix_destino.valor,
            "tipo_chave_pix": entity.chave_pix_destino.tipo.value,
            "data_efetivacao": entity.data_efetivacao,
            "transacao_original_id": entity.transacao_original_id,
        }
