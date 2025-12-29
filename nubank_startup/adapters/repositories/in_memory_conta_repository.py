from datetime import date
from decimal import Decimal
from uuid import UUID

from nubank_startup.domain.entities import Conta, StatusTransacao, TipoTransacao
from nubank_startup.domain.repositories import ContaRepositoryAbstract
from nubank_startup.domain.value_objects import ChavePix, Dinheiro


class InMemoryContaRepository(ContaRepositoryAbstract):
    """
    Implementação in-memory do repositório de contas.

    Útil para testes e desenvolvimento sem banco de dados.
    """

    def __init__(self) -> None:
        self._contas: dict[UUID, Conta] = {}
        self._chaves_pix: dict[str, UUID] = {}  # chave_valor -> conta_id
        self._chaves_por_conta: dict[UUID, list[tuple[str, str]]] = {}  # conta_id -> [(valor, tipo)]
        self._transacoes_por_conta: dict[UUID, list] = {}  # Para calcular limite diário

    async def buscar_por_id(self, conta_id: UUID) -> Conta | None:
        """Busca uma conta pelo ID."""
        conta = self._contas.get(conta_id)
        if conta:
            # Retorna uma cópia para simular comportamento de ORM
            return Conta.model_validate(conta.model_dump())
        return None

    async def buscar_por_chave_pix(self, chave_pix: ChavePix) -> Conta | None:
        """Busca uma conta pela chave PIX."""
        conta_id = self._chaves_pix.get(chave_pix.valor)
        if conta_id:
            return await self.buscar_por_id(conta_id)
        return None

    async def salvar(self, conta: Conta) -> Conta:
        """Salva ou atualiza uma conta."""
        self._contas[conta.id] = Conta.model_validate(conta.model_dump())
        return conta

    def registrar_chave_pix(self, chave_pix: ChavePix, conta_id: UUID) -> None:
        """Registra uma chave PIX para uma conta."""
        self._chaves_pix[chave_pix.valor] = conta_id

    async def calcular_total_pix_dia(self, conta_id: UUID, data: date) -> Dinheiro:
        """Calcula o total de PIX enviados no dia."""
        # Em uma implementação real, isso consultaria as transações do dia
        transacoes = self._transacoes_por_conta.get(conta_id, [])

        total = Decimal("0")
        for transacao in transacoes:
            if (
                transacao.data_criacao.date() == data
                and transacao.tipo == TipoTransacao.PIX_ENVIADO
                and transacao.status == StatusTransacao.APROVADA
            ):
                total += transacao.valor.valor

        return Dinheiro(valor=total)

    def registrar_transacao(self, conta_id: UUID, transacao) -> None:
        """Registra uma transação para a conta (para cálculo de limite)."""
        if conta_id not in self._transacoes_por_conta:
            self._transacoes_por_conta[conta_id] = []
        self._transacoes_por_conta[conta_id].append(transacao)

    async def listar(self, skip: int = 0, limit: int = 100) -> list[Conta]:
        """Lista contas com paginação."""
        contas = list(self._contas.values())
        return [Conta.model_validate(c.model_dump()) for c in contas[skip : skip + limit]]

    async def contar_total(self) -> int:
        """Conta o total de contas."""
        return len(self._contas)

    async def salvar_chave_pix(self, conta_id: UUID, chave_pix: str, tipo: str) -> None:
        """Salva uma chave PIX para uma conta."""
        self._chaves_pix[chave_pix] = conta_id
        if conta_id not in self._chaves_por_conta:
            self._chaves_por_conta[conta_id] = []
        self._chaves_por_conta[conta_id].append((chave_pix, tipo))

    async def buscar_chave_pix(self, conta_id: UUID) -> str | None:
        """Busca a primeira chave PIX de uma conta."""
        chaves = self._chaves_por_conta.get(conta_id, [])
        if chaves:
            return chaves[0][0]  # Retorna o valor da primeira chave
        return None
