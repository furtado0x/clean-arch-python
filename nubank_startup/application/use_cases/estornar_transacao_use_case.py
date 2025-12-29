from dataclasses import dataclass, field

from nubank_startup.application.dtos import EstornarTransacaoInput, EstornarTransacaoOutput
from nubank_startup.application.steps.estornar_transacao import (
    NotificarPartesStep,
    ProcessarEstornoStep,
    ValidarTransacaoExistenteStep,
    VerificarElegibilidadeEstornoStep,
    VerificarSaldoDestinoStep,
)
from nubank_startup.application.use_cases.base import BaseUseCase
from nubank_startup.domain.entities import Conta, Transacao
from nubank_startup.domain.gateways import NotificacaoGatewayAbstract
from nubank_startup.domain.unit_of_work import UnitOfWorkAbstract


@dataclass
class EstornarTransacaoUseCase(BaseUseCase):
    """
    Use Case para estornar uma transação PIX.

    Steps:
    1. ValidarTransacaoExistenteStep - Valida se a transação existe
    2. VerificarElegibilidadeEstornoStep - Verifica regras de estorno (prazo, status)
    3. VerificarSaldoDestinoStep - Verifica se destino tem saldo para devolver
    4. ProcessarEstornoStep - Processa o estorno
    5. NotificarPartesStep - Notifica as partes e gera output
    """

    # Dependências injetadas
    _uow: UnitOfWorkAbstract
    notificacao_gateway: NotificacaoGatewayAbstract

    # Input
    input_dto: EstornarTransacaoInput

    # Contexto compartilhado entre steps (preenchido durante execução)
    transacao_original: Transacao = field(init=False, default=None)
    transacao_estorno: Transacao = field(init=False, default=None)
    conta_origem: Conta = field(init=False, default=None)
    conta_destino: Conta = field(init=False, default=None)

    # Output
    output_dto: EstornarTransacaoOutput = field(init=False, default=None)

    def __post_init__(self) -> None:
        super().__init__(
            steps=[
                ValidarTransacaoExistenteStep,
                VerificarElegibilidadeEstornoStep,
                VerificarSaldoDestinoStep,
                ProcessarEstornoStep,
                NotificarPartesStep,
            ]
        )
