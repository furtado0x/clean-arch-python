from fastapi import APIRouter, HTTPException, status

from nubank_startup.adapters.fastapi.containers import container
from nubank_startup.adapters.fastapi.schemas.pix_schemas import (
    ErrorResponse,
    EstornarTransacaoRequest,
    EstornarTransacaoResponse,
    RealizarPixRequest,
    RealizarPixResponse,
)
from nubank_startup.application.dtos import EstornarTransacaoInput, RealizarPixInput
from nubank_startup.application.use_cases import StopUseCaseException
from nubank_startup.domain.exceptions import DomainException
from nubank_startup.domain.value_objects import ChavePix, TipoChavePix

router = APIRouter(prefix="/pix", tags=["PIX"])


@router.post(
    "/",
    response_model=RealizarPixResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
    },
)
async def realizar_pix(request: RealizarPixRequest) -> RealizarPixResponse:
    """
    Realiza uma transferência PIX.

    - Valida a chave PIX no BACEN
    - Verifica saldo e limite diário
    - Analisa fraude
    - Executa a transferência
    - Notifica o destinatário
    """
    chave_pix = ChavePix(
        valor=request.chave_pix_destino,
        tipo=TipoChavePix(request.tipo_chave_pix.value),
    )

    input_dto = RealizarPixInput(
        conta_origem_id=request.conta_origem_id,
        chave_pix_destino=chave_pix,
        valor=request.valor,
        descricao=request.descricao,
    )

    use_case = container.realizar_pix_use_case(input_dto=input_dto)

    try:
        await use_case.run()
    except StopUseCaseException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.message,
        ) from e
    except DomainException as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=e.message,
        ) from e

    return RealizarPixResponse(**use_case.output_dto.model_dump())


@router.post(
    "/estorno",
    response_model=EstornarTransacaoResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
    },
)
async def estornar_transacao(request: EstornarTransacaoRequest) -> EstornarTransacaoResponse:
    """
    Estorna uma transação PIX.

    - Verifica se a transação existe
    - Verifica elegibilidade (prazo, status)
    - Verifica saldo do destinatário
    - Processa o estorno
    - Notifica as partes
    """
    input_dto = EstornarTransacaoInput(
        transacao_id=request.transacao_id,
        motivo=request.motivo,
    )

    use_case = container.estornar_transacao_use_case(input_dto=input_dto)

    try:
        await use_case.run()
    except StopUseCaseException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.message,
        ) from e
    except DomainException as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=e.message,
        ) from e

    return EstornarTransacaoResponse(**use_case.output_dto.model_dump())
