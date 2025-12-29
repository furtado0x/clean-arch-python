from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class GatewaySettings(BaseSettings):
    """Configurações dos gateways externos."""

    model_config = ConfigDict(
        env_prefix="GATEWAY_",
        case_sensitive=False,
    )

    # BACEN Gateway
    BACEN_BASE_URL: str = "http://mock-server:8080/bacen"
    BACEN_TIMEOUT: int = 30
    BACEN_API_KEY: str = ""

    # AntiFraude Gateway
    ANTIFRAUDE_BASE_URL: str = "http://mock-server:8080/antifraude"
    ANTIFRAUDE_TIMEOUT: int = 30
    ANTIFRAUDE_API_KEY: str = ""

    # Notificacao Gateway
    NOTIFICACAO_BASE_URL: str = "http://mock-server:8080/notificacao"
    NOTIFICACAO_TIMEOUT: int = 10
    NOTIFICACAO_API_KEY: str = ""


# Instância global
gateway_settings = GatewaySettings()
