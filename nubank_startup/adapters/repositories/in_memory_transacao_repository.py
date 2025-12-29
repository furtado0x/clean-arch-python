from uuid import UUID

from nubank_startup.domain.entities import TipoTransacao, Transacao
from nubank_startup.domain.repositories import TransacaoRepositoryAbstract


class InMemoryTransacaoRepository(TransacaoRepositoryAbstract):
    """
    Implementação in-memory do repositório de transações.

    Útil para testes e desenvolvimento sem banco de dados.
    """

    def __init__(self) -> None:
        self._transacoes: dict[UUID, Transacao] = {}

    async def buscar_por_id(self, transacao_id: UUID) -> Transacao | None:
        """Busca uma transação pelo ID."""
        transacao = self._transacoes.get(transacao_id)
        if transacao:
            # Retorna uma cópia para simular comportamento de ORM
            return Transacao.model_validate(transacao.model_dump())
        return None

    async def salvar(self, transacao: Transacao) -> Transacao:
        """Salva ou atualiza uma transação."""
        self._transacoes[transacao.id] = Transacao.model_validate(transacao.model_dump())
        return transacao

    async def existe_estorno_para_transacao(self, transacao_original_id: UUID) -> bool:
        """Verifica se já existe um estorno para a transação."""
        for transacao in self._transacoes.values():
            if (
                transacao.tipo == TipoTransacao.ESTORNO
                and transacao.transacao_original_id == transacao_original_id
            ):
                return True
        return False

    def listar_todas(self) -> list[Transacao]:
        """Lista todas as transações (para debug/testes)."""
        return list(self._transacoes.values())
