"""
Dependency Injection Container para FastAPI.

Usa a biblioteca dependency-injector para gerenciar dependências.
"""

from dependency_injector import containers, providers

from nubank_startup.adapters.fastapi.models.base import SessionLocal
from nubank_startup.adapters.fastapi.unit_of_work import SQLAlchemyUnitOfWork
from nubank_startup.adapters.gateways import (
    AntiFraudeHttpGateway,
    BacenHttpGateway,
    GatewayConfig,
    NotificacaoHttpGateway,
)
from nubank_startup.adapters.http_client import HttpxHttpClient
from nubank_startup.application.use_cases import (
    ConsultarSaldoUseCase,
    CriarContaUseCase,
    EstornarTransacaoUseCase,
    ListarContasUseCase,
    RealizarPixUseCase,
)
from nubank_startup.config import gateway_settings


class FastAPIContainer(containers.DeclarativeContainer):
    """
    Container de DI para FastAPI.

    Providers:
        - Factory: uow, use cases (nova instância por request)
        - Singleton: http_client, gateways (mesma instância para toda a aplicação)
    """

    # Session factory do SQLAlchemy
    session_factory = providers.Object(SessionLocal)

    # Unit of Work - Factory (nova instância por request)
    uow = providers.Factory(
        SQLAlchemyUnitOfWork,
        session_factory=session_factory,
    )

    # HTTP Client - Singleton (reutiliza conexões)
    http_client = providers.Singleton(HttpxHttpClient)

    # Gateway Configs - Singleton
    bacen_config = providers.Singleton(
        GatewayConfig,
        base_url=gateway_settings.BACEN_BASE_URL,
        timeout=gateway_settings.BACEN_TIMEOUT,
        api_key=gateway_settings.BACEN_API_KEY,
    )

    antifraude_config = providers.Singleton(
        GatewayConfig,
        base_url=gateway_settings.ANTIFRAUDE_BASE_URL,
        timeout=gateway_settings.ANTIFRAUDE_TIMEOUT,
        api_key=gateway_settings.ANTIFRAUDE_API_KEY,
    )

    notificacao_config = providers.Singleton(
        GatewayConfig,
        base_url=gateway_settings.NOTIFICACAO_BASE_URL,
        timeout=gateway_settings.NOTIFICACAO_TIMEOUT,
        api_key=gateway_settings.NOTIFICACAO_API_KEY,
    )

    # Gateways HTTP - Singleton (mesma instância para toda a aplicação)
    bacen_gateway = providers.Singleton(
        BacenHttpGateway,
        http_client=http_client,
        config=bacen_config,
    )

    antifraude_gateway = providers.Singleton(
        AntiFraudeHttpGateway,
        http_client=http_client,
        config=antifraude_config,
    )

    notificacao_gateway = providers.Singleton(
        NotificacaoHttpGateway,
        http_client=http_client,
        config=notificacao_config,
    )

    # Use Cases - Factory (nova instância por execução)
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

    criar_conta_use_case = providers.Factory(
        CriarContaUseCase,
        _uow=uow,
    )

    consultar_saldo_use_case = providers.Factory(
        ConsultarSaldoUseCase,
        _uow=uow,
    )

    listar_contas_use_case = providers.Factory(
        ListarContasUseCase,
        _uow=uow,
    )


# Container global
container = FastAPIContainer()
