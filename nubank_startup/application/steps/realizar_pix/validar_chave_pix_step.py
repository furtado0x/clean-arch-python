from typing import TYPE_CHECKING

from nubank_startup.application.steps.base import BaseStep
from nubank_startup.application.use_cases.base import StopUseCaseException
from nubank_startup.domain.exceptions import ChavePixNaoEncontradaException

if TYPE_CHECKING:
    from nubank_startup.application.use_cases.realizar_pix_use_case import RealizarPixUseCase


class ValidarChavePixStep(BaseStep["RealizarPixUseCase"]):
    """
    Step 1: Valida se a chave PIX existe no BACEN e busca a conta destino.
    """

    async def _run(self) -> None:
        bacen_gateway = self.use_case.bacen_gateway
        chave_pix = self.use_case.input_dto.chave_pix_destino

        # Valida a chave no BACEN
        if not await bacen_gateway.validar_chave_pix(chave_pix):
            raise StopUseCaseException("Chave PIX não encontrada no BACEN")

        # Busca a conta destino
        conta_destino_id = await bacen_gateway.buscar_conta_por_chave(chave_pix)

        if not conta_destino_id:
            raise ChavePixNaoEncontradaException(
                f"Conta não encontrada para a chave PIX: {chave_pix}"
            )

        # Salva no contexto do use case
        self.use_case.conta_destino_id = conta_destino_id
