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
from nubank_startup.application.dtos import EstornarTransacaoInput, RealizarPixInput
from nubank_startup.application.use_cases import (
    EstornarTransacaoUseCase,
    RealizarPixUseCase,
    StopUseCaseException,
)
from nubank_startup.domain.entities import Conta, ContaStatus, StatusTransacao
from nubank_startup.domain.exceptions import (
    SaldoInsuficienteException,
    TransacaoNaoEncontradaException,
)
from nubank_startup.domain.value_objects import ChavePix, Dinheiro


@pytest.fixture
async def setup_estorno():
    """Setup para os testes de estorno."""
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


async def realizar_pix(setup, valor: Decimal = Decimal("100.00")) -> RealizarPixUseCase:
    """Helper para realizar um PIX de teste."""
    input_dto = RealizarPixInput(
        conta_origem_id=setup["conta_origem"].id,
        chave_pix_destino=setup["chave_pix_destino"],
        valor=valor,
    )

    use_case = RealizarPixUseCase(
        _uow=setup["uow"],
        bacen_gateway=setup["bacen_gateway"],
        antifraude_gateway=setup["antifraude_gateway"],
        notificacao_gateway=setup["notificacao_gateway"],
        input_dto=input_dto,
    )

    await use_case.run()
    return use_case


class TestEstornarTransacaoUseCase:
    """Testes para o use case EstornarTransacao."""

    async def test_estornar_transacao_com_sucesso(self, setup_estorno):
        """Testa estorno bem sucedido."""
        # Realiza o PIX
        pix_use_case = await realizar_pix(setup_estorno, valor=Decimal("100.00"))
        transacao_id = pix_use_case.output_dto.transacao_id

        # Verifica saldos após PIX
        conta_origem_apos_pix = await setup_estorno["conta_repository"].buscar_por_id(
            setup_estorno["conta_origem"].id
        )
        conta_destino_apos_pix = await setup_estorno["conta_repository"].buscar_por_id(
            setup_estorno["conta_destino"].id
        )
        assert conta_origem_apos_pix.saldo.valor == Decimal("900.00")
        assert conta_destino_apos_pix.saldo.valor == Decimal("600.00")

        # Limpa notificações para verificar apenas as do estorno
        setup_estorno["notificacao_gateway"].limpar_notificacoes()

        # Estorna o PIX
        input_dto = EstornarTransacaoInput(
            transacao_id=transacao_id,
            motivo="Solicitação do cliente",
        )

        estorno_use_case = EstornarTransacaoUseCase(
            _uow=setup_estorno["uow"],
            notificacao_gateway=setup_estorno["notificacao_gateway"],
            input_dto=input_dto,
        )

        await estorno_use_case.run()

        # Verifica output
        assert estorno_use_case.output_dto is not None
        assert estorno_use_case.output_dto.transacao_original_id == transacao_id
        assert estorno_use_case.output_dto.motivo == "Solicitação do cliente"

        # Verifica saldos após estorno (voltam ao original)
        conta_origem_apos_estorno = await setup_estorno["conta_repository"].buscar_por_id(
            setup_estorno["conta_origem"].id
        )
        conta_destino_apos_estorno = await setup_estorno["conta_repository"].buscar_por_id(
            setup_estorno["conta_destino"].id
        )
        assert conta_origem_apos_estorno.saldo.valor == Decimal("1000.00")
        assert conta_destino_apos_estorno.saldo.valor == Decimal("500.00")

        # Verifica status da transação original
        transacao_original = await setup_estorno["transacao_repository"].buscar_por_id(transacao_id)
        assert transacao_original.status == StatusTransacao.ESTORNADA

    async def test_estornar_transacao_inexistente(self, setup_estorno):
        """Testa estorno de transação que não existe."""
        input_dto = EstornarTransacaoInput(
            transacao_id=uuid4(),  # ID inexistente
        )

        use_case = EstornarTransacaoUseCase(
            _uow=setup_estorno["uow"],
            notificacao_gateway=setup_estorno["notificacao_gateway"],
            input_dto=input_dto,
        )

        with pytest.raises(TransacaoNaoEncontradaException):
            await use_case.run()

    async def test_estornar_transacao_ja_estornada(self, setup_estorno):
        """Testa tentativa de estornar transação já estornada."""
        # Realiza e estorna o PIX
        pix_use_case = await realizar_pix(setup_estorno)
        transacao_id = pix_use_case.output_dto.transacao_id

        input_dto = EstornarTransacaoInput(transacao_id=transacao_id)

        # Primeiro estorno
        use_case1 = EstornarTransacaoUseCase(
            _uow=setup_estorno["uow"],
            notificacao_gateway=setup_estorno["notificacao_gateway"],
            input_dto=input_dto,
        )
        await use_case1.run()

        # Tenta estornar novamente
        use_case2 = EstornarTransacaoUseCase(
            _uow=setup_estorno["uow"],
            notificacao_gateway=setup_estorno["notificacao_gateway"],
            input_dto=input_dto,
        )

        with pytest.raises(StopUseCaseException, match="Já existe um estorno"):
            await use_case2.run()

    async def test_estornar_sem_saldo_no_destino(self, setup_estorno):
        """Testa estorno quando destinatário gastou o dinheiro."""
        # Realiza o PIX
        pix_use_case = await realizar_pix(setup_estorno, valor=Decimal("100.00"))
        transacao_id = pix_use_case.output_dto.transacao_id

        # Destino gasta todo o dinheiro
        conta_destino = await setup_estorno["conta_repository"].buscar_por_id(
            setup_estorno["conta_destino"].id
        )
        conta_destino.saldo = Dinheiro(valor=Decimal("50.00"))  # Menos que o valor do PIX
        await setup_estorno["conta_repository"].salvar(conta_destino)

        # Tenta estornar
        input_dto = EstornarTransacaoInput(transacao_id=transacao_id)

        use_case = EstornarTransacaoUseCase(
            _uow=setup_estorno["uow"],
            notificacao_gateway=setup_estorno["notificacao_gateway"],
            input_dto=input_dto,
        )

        with pytest.raises(SaldoInsuficienteException):
            await use_case.run()

    async def test_notificacoes_enviadas_no_estorno(self, setup_estorno):
        """Verifica que notificações são enviadas no estorno."""
        pix_use_case = await realizar_pix(setup_estorno)
        transacao_id = pix_use_case.output_dto.transacao_id

        setup_estorno["notificacao_gateway"].limpar_notificacoes()

        input_dto = EstornarTransacaoInput(transacao_id=transacao_id)
        use_case = EstornarTransacaoUseCase(
            _uow=setup_estorno["uow"],
            notificacao_gateway=setup_estorno["notificacao_gateway"],
            input_dto=input_dto,
        )
        await use_case.run()

        notificacoes = setup_estorno["notificacao_gateway"].get_notificacoes()
        tipos = [n["tipo"] for n in notificacoes]

        assert "estorno_realizado" in tipos
        assert "estorno_recebido" in tipos
