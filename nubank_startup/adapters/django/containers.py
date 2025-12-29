"""
Dependency Injection Container para Django.

Usa a biblioteca dependency-injector para gerenciar dependências.
Configurado para usar Django ORM como backend de persistência.
"""

from dependency_injector import containers, providers

from nubank_startup.adapters.django.repositories.django_conta_repository import (
    DjangoContaRepository,
)
from nubank_startup.adapters.django.repositories.django_transacao_repository import (
    DjangoTransacaoRepository,
)
from nubank_startup.adapters.django.unit_of_work import DjangoUnitOfWork
from nubank_startup.adapters.gateways import (
    AntiFraudeGatewayMock,
    BacenGatewayMock,
    NotificacaoGatewayMock,
)
from nubank_startup.application.use_cases import (
    ConsultarSaldoUseCase,
    CriarContaUseCase,
    EstornarTransacaoUseCase,
    ListarContasUseCase,
    RealizarPixUseCase,
)


class DjangoContainer(containers.DeclarativeContainer):
    """
    Container de DI para Django usando dependency-injector.

    Django ORM gerencia conexões automaticamente, então não precisamos
    de session injection como no SQLAlchemy.

    Providers:
        - Singleton: repositórios e serviços (Django gerencia conexões)
        - Factory: use cases (criados por request)

    Nota: O wiring é feito manualmente no apps.py para evitar imports circulares.
    """

    # Unit of Work - Factory (nova instância por execução)
    uow = providers.Factory(DjangoUnitOfWork)

    # Repositories - Singleton (Django ORM gerencia conexões automaticamente)
    conta_repository = providers.Singleton(DjangoContaRepository)

    transacao_repository = providers.Singleton(DjangoTransacaoRepository)

    # Gateways - Singleton (mesma instância para toda a aplicação)
    bacen_gateway = providers.Singleton(BacenGatewayMock)

    antifraude_gateway = providers.Singleton(AntiFraudeGatewayMock)

    notificacao_gateway = providers.Singleton(NotificacaoGatewayMock)

    # Use Cases - Factory (nova instância por execução)
    # Nota: input_dto é passado na chamada, não na configuração

    # Conta Use Cases
    criar_conta_use_case = providers.Factory(
        CriarContaUseCase,
        _uow=uow,
    )

    listar_contas_use_case = providers.Factory(
        ListarContasUseCase,
        _uow=uow,
    )

    consultar_saldo_use_case = providers.Factory(
        ConsultarSaldoUseCase,
        _uow=uow,
    )

    # PIX Use Cases
    realizar_pix_use_case = providers.Factory(
        RealizarPixUseCase,
        _uow=uow,
        bacen_gateway=bacen_gateway,
        antifraude_gateway=antifraude_gateway,
        notificacao_gateway=notificacao_gateway,
    )

    estornar_transacao_use_case = providers.Factory(
        EstornarTransacaoUseCase,
        _uow=uow,
        notificacao_gateway=notificacao_gateway,
    )


# Container global - inicializado no startup da aplicação
container = DjangoContainer()


def get_container() -> DjangoContainer:
    """Retorna o container global."""
    return container
