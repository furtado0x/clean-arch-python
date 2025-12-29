from dataclasses import dataclass, field
from uuid import UUID

from nubank_startup.application.dtos import RealizarPixInput, RealizarPixOutput
from nubank_startup.application.steps.realizar_pix import (
    AnalisarAntiFraudeStep,
    EmitirComprovanteStep,
    ExecutarTransferenciaStep,
    NotificarDestinatarioStep,
    ValidarChavePixStep,
    VerificarContaAtivaStep,
    VerificarLimiteDiarioStep,
    VerificarSaldoStep,
)
from nubank_startup.application.use_cases.base import BaseUseCase
from nubank_startup.domain.entities import Conta, Transacao
from nubank_startup.domain.gateways import (
    AntiFraudeGatewayAbstract,
    BacenGatewayAbstract,
    NotificacaoGatewayAbstract,
    ResultadoAnalise,
)
from nubank_startup.domain.unit_of_work import UnitOfWorkAbstract


@dataclass
class RealizarPixUseCase(BaseUseCase):
    """
    Use Case para realizar uma transferência PIX.

    Steps:
    1. ValidarChavePixStep - Valida a chave PIX no BACEN
    2. VerificarContaAtivaStep - Verifica se a conta origem está ativa
    3. VerificarSaldoStep - Verifica saldo suficiente
    4. VerificarLimiteDiarioStep - Verifica limite diário de PIX
    5. AnalisarAntiFraudeStep - Análise de fraude
    6. ExecutarTransferenciaStep - Executa a transferência
    7. NotificarDestinatarioStep - Notifica o destinatário
    8. EmitirComprovanteStep - Gera o comprovante
    """

    # Dependências injetadas
    _uow: UnitOfWorkAbstract
    bacen_gateway: BacenGatewayAbstract
    antifraude_gateway: AntiFraudeGatewayAbstract
    notificacao_gateway: NotificacaoGatewayAbstract

    # Input
    input_dto: RealizarPixInput

    # Contexto compartilhado entre steps (preenchido durante execução)
    conta_origem: Conta | None = field(init=False, default=None)
    conta_destino: Conta | None = field(init=False, default=None)
    conta_destino_id: UUID | None = field(init=False, default=None)
    transacao: Transacao | None = field(init=False, default=None)
    resultado_antifraude: ResultadoAnalise | None = field(init=False, default=None)

    # Output
    output_dto: RealizarPixOutput | None = field(init=False, default=None)

    def __post_init__(self) -> None:
        super().__init__(
            steps=[
                ValidarChavePixStep,
                VerificarContaAtivaStep,
                VerificarSaldoStep,
                VerificarLimiteDiarioStep,
                AnalisarAntiFraudeStep,
                ExecutarTransferenciaStep,
                NotificarDestinatarioStep,
                EmitirComprovanteStep,
            ]
        )
