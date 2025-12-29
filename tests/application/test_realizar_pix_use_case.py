from decimal import Decimal
from uuid import uuid4

import pytest

from nubank_startup.adapters.gateways import (
    AntiFraudeGatewayMock,
    BacenGatewayMock,
    NotificacaoGatewayMock,
)
from nubank_startup.adapters.repositories import (
    InMemoryContaRepository,
    InMemoryTransacaoRepository,
    InMemoryUnitOfWork,
)
from nubank_startup.application.dtos import RealizarPixInput
from nubank_startup.application.use_cases import RealizarPixUseCase, StopUseCaseException
from nubank_startup.domain.entities import Conta, ContaStatus
from nubank_startup.domain.exceptions import (
    LimiteDiarioExcedidoException,
    SaldoInsuficienteException,
    TransacaoSuspeitaException,
)
from nubank_startup.domain.value_objects import ChavePix, Dinheiro


@pytest.fixture
async def setup_pix():
    """Setup para os testes de PIX."""
    # Repositories
    conta_repository = InMemoryContaRepository()
    transacao_repository = InMemoryTransacaoRepository()

    # Unit of Work
    uow = InMemoryUnitOfWork(
        conta_repository=conta_repository,
        transacao_repository=transacao_repository,
    )

    # Gateways
    bacen_gateway = BacenGatewayMock()
    antifraude_gateway = AntiFraudeGatewayMock()
    notificacao_gateway = NotificacaoGatewayMock()

    # Contas de teste
    conta_origem = Conta(
        id=uuid4(),
        numero="12345-6",
        agencia="0001",
        usuario_id=uuid4(),
        saldo=Dinheiro(valor=Decimal("1000.00")),
        limite_pix_diario=Dinheiro(valor=Decimal("5000.00")),
        status=ContaStatus.ATIVA,
    )

    conta_destino = Conta(
        id=uuid4(),
        numero="65432-1",
        agencia="0001",
        usuario_id=uuid4(),
        saldo=Dinheiro(valor=Decimal("500.00")),
        limite_pix_diario=Dinheiro(valor=Decimal("5000.00")),
        status=ContaStatus.ATIVA,
    )

    # Salva contas
    await conta_repository.salvar(conta_origem)
    await conta_repository.salvar(conta_destino)

    # Registra chave PIX no BACEN
    chave_pix_destino = ChavePix.criar_email("destino@email.com")
    bacen_gateway.registrar_chave(chave_pix_destino, conta_destino.id)
    conta_repository.registrar_chave_pix(chave_pix_destino, conta_destino.id)

    return {
        "uow": uow,
        "conta_repository": conta_repository,
        "transacao_repository": transacao_repository,
        "bacen_gateway": bacen_gateway,
        "antifraude_gateway": antifraude_gateway,
        "notificacao_gateway": notificacao_gateway,
        "conta_origem": conta_origem,
        "conta_destino": conta_destino,
        "chave_pix_destino": chave_pix_destino,
    }


def criar_use_case(setup, valor: Decimal, descricao: str = None) -> RealizarPixUseCase:
    """Helper para criar o use case."""
    input_dto = RealizarPixInput(
        conta_origem_id=setup["conta_origem"].id,
        chave_pix_destino=setup["chave_pix_destino"],
        valor=valor,
        descricao=descricao,
    )

    return RealizarPixUseCase(
        _uow=setup["uow"],
        bacen_gateway=setup["bacen_gateway"],
        antifraude_gateway=setup["antifraude_gateway"],
        notificacao_gateway=setup["notificacao_gateway"],
        input_dto=input_dto,
    )


class TestRealizarPixUseCase:
    """Testes para o use case RealizarPix."""

    async def test_realizar_pix_com_sucesso(self, setup_pix):
        """Testa um PIX bem sucedido."""
        use_case = criar_use_case(setup_pix, valor=Decimal("100.00"), descricao="Pagamento teste")

        await use_case.run()

        # Verifica output
        assert use_case.output_dto is not None
        assert use_case.output_dto.valor == "R$ 100,00"
        assert use_case.output_dto.conta_origem_id == setup_pix["conta_origem"].id
        assert use_case.output_dto.conta_destino_id == setup_pix["conta_destino"].id

        # Verifica saldos
        conta_origem_atualizada = await setup_pix["conta_repository"].buscar_por_id(
            setup_pix["conta_origem"].id
        )
        conta_destino_atualizada = await setup_pix["conta_repository"].buscar_por_id(
            setup_pix["conta_destino"].id
        )

        assert conta_origem_atualizada.saldo.valor == Decimal("900.00")
        assert conta_destino_atualizada.saldo.valor == Decimal("600.00")

        # Verifica que commit foi chamado
        assert setup_pix["uow"].committed

    async def test_pix_chave_inexistente(self, setup_pix):
        """Testa PIX para chave que não existe no BACEN."""
        chave_inexistente = ChavePix.criar_email("naoexiste@email.com")

        input_dto = RealizarPixInput(
            conta_origem_id=setup_pix["conta_origem"].id,
            chave_pix_destino=chave_inexistente,
            valor=Decimal("100.00"),
        )

        use_case = RealizarPixUseCase(
            _uow=setup_pix["uow"],
            bacen_gateway=setup_pix["bacen_gateway"],
            antifraude_gateway=setup_pix["antifraude_gateway"],
            notificacao_gateway=setup_pix["notificacao_gateway"],
            input_dto=input_dto,
        )

        with pytest.raises(StopUseCaseException, match="Chave PIX não encontrada"):
            await use_case.run()

    async def test_pix_saldo_insuficiente(self, setup_pix):
        """Testa PIX com saldo insuficiente."""
        use_case = criar_use_case(setup_pix, valor=Decimal("5000.00"))  # Maior que o saldo

        with pytest.raises(SaldoInsuficienteException):
            await use_case.run()

    async def test_pix_limite_diario_excedido(self, setup_pix):
        """Testa PIX que excede limite diário."""
        # Cria conta com limite baixo
        conta_origem_limite_baixo = Conta(
            id=uuid4(),
            numero="99999-9",
            agencia="0001",
            usuario_id=uuid4(),
            saldo=Dinheiro(valor=Decimal("10000.00")),
            limite_pix_diario=Dinheiro(valor=Decimal("100.00")),  # Limite baixo
            status=ContaStatus.ATIVA,
        )
        await setup_pix["conta_repository"].salvar(conta_origem_limite_baixo)

        input_dto = RealizarPixInput(
            conta_origem_id=conta_origem_limite_baixo.id,
            chave_pix_destino=setup_pix["chave_pix_destino"],
            valor=Decimal("500.00"),  # Maior que o limite diário
        )

        use_case = RealizarPixUseCase(
            _uow=setup_pix["uow"],
            bacen_gateway=setup_pix["bacen_gateway"],
            antifraude_gateway=setup_pix["antifraude_gateway"],
            notificacao_gateway=setup_pix["notificacao_gateway"],
            input_dto=input_dto,
        )

        with pytest.raises(LimiteDiarioExcedidoException):
            await use_case.run()

    async def test_pix_bloqueado_por_antifraude(self, setup_pix):
        """Testa PIX bloqueado por análise de fraude."""
        # Ajusta saldo e limite para permitir valor alto
        setup_pix["conta_origem"].saldo = Dinheiro(valor=Decimal("100000.00"))
        setup_pix["conta_origem"].limite_pix_diario = Dinheiro(valor=Decimal("100000.00"))
        await setup_pix["conta_repository"].salvar(setup_pix["conta_origem"])

        # Valor muito alto é bloqueado pelo mock de antifraude
        use_case = criar_use_case(setup_pix, valor=Decimal("60000.00"))

        with pytest.raises(TransacaoSuspeitaException, match="fraude"):
            await use_case.run()

    async def test_pix_conta_origem_bloqueada(self, setup_pix):
        """Testa PIX com conta origem bloqueada."""
        setup_pix["conta_origem"].bloquear()
        await setup_pix["conta_repository"].salvar(setup_pix["conta_origem"])

        use_case = criar_use_case(setup_pix, valor=Decimal("100.00"))

        with pytest.raises(StopUseCaseException, match="bloqueada"):
            await use_case.run()

    async def test_notificacao_enviada(self, setup_pix):
        """Verifica que notificações são enviadas após PIX."""
        use_case = criar_use_case(setup_pix, valor=Decimal("100.00"))

        await use_case.run()

        notificacoes = setup_pix["notificacao_gateway"].get_notificacoes()
        assert len(notificacoes) >= 1
        assert any(n["tipo"] == "pix_recebido" for n in notificacoes)
