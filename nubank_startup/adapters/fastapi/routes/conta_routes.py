from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, status

from nubank_startup.adapters.fastapi.containers import container
from nubank_startup.adapters.fastapi.schemas.conta_schemas import (
    ConsultarSaldoResponse,
    ContaItemResponse,
    CriarContaRequest,
    CriarContaResponse,
    ListarContasResponse,
)
from nubank_startup.adapters.fastapi.schemas.pix_schemas import ErrorResponse
from nubank_startup.application.dtos import (
    ConsultarSaldoInput,
    CriarContaInput,
    ListarContasInput,
)
from nubank_startup.domain.exceptions import DomainException

router = APIRouter(prefix="/contas", tags=["Contas"])


@router.post(
    "/",
    response_model=CriarContaResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse},
    },
)
async def criar_conta(request: CriarContaRequest) -> CriarContaResponse:
    """
    Cria uma nova conta bancária.

    - CPF e nome do titular são obrigatórios
    - Número da conta e agência são gerados automaticamente
    - Conta inicia com saldo de R$ 1.000.000,00
    - Chave PIX aleatória é criada automaticamente
    """
    input_dto = CriarContaInput(
        cpf=request.cpf,
        nome_titular=request.nome_titular,
    )

    use_case = container.criar_conta_use_case(input_dto=input_dto)

    try:
        await use_case.run()
    except DomainException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.message,
        )

    return CriarContaResponse(**use_case.output_dto.model_dump())


@router.get(
    "/",
    response_model=ListarContasResponse,
)
async def listar_contas(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=1000),
) -> ListarContasResponse:
    """
    Lista todas as contas.

    - Suporta paginação com skip e limit
    - Retorna lista de contas ordenada por data de criação
    """
    input_dto = ListarContasInput(skip=skip, limit=limit)

    use_case = container.listar_contas_use_case(input_dto=input_dto)
    await use_case.run()

    contas = [
        ContaItemResponse(
            id=c.id,
            numero=c.numero,
            agencia=c.agencia,
            saldo=c.saldo,
            status=c.status,
            chave_pix=c.chave_pix,
            created_at=c.created_at,
        )
        for c in use_case.output_dto.contas
    ]

    return ListarContasResponse(contas=contas, total=use_case.output_dto.total)


@router.get(
    "/{conta_id}/saldo",
    response_model=ConsultarSaldoResponse,
    responses={
        404: {"model": ErrorResponse},
    },
)
async def consultar_saldo(conta_id: UUID) -> ConsultarSaldoResponse:
    """
    Consulta o saldo de uma conta.

    - Retorna o saldo formatado em reais
    - Retorna 404 se a conta não existir
    """
    input_dto = ConsultarSaldoInput(conta_id=conta_id)

    use_case = container.consultar_saldo_use_case(input_dto=input_dto)

    try:
        await use_case.run()
    except DomainException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message,
        )

    return ConsultarSaldoResponse(**use_case.output_dto.model_dump())
