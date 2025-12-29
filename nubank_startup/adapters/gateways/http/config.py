from dataclasses import dataclass


@dataclass(frozen=True)
class GatewayConfig:
    """Configuração base para um gateway HTTP."""

    base_url: str
    timeout: int
    api_key: str = ""

    def get_headers(self) -> dict[str, str]:
        """Retorna headers padrão para requisições."""
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers
