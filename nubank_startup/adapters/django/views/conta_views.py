from uuid import UUID

from adrf.views import APIView
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response

from nubank_startup.adapters.django.containers import container
from nubank_startup.adapters.django.serializers.conta_serializers import (
    ConsultarSaldoResponseSerializer,
    CriarContaResponseSerializer,
    CriarContaSerializer,
    ListarContasQuerySerializer,
    ListarContasResponseSerializer,
)
from nubank_startup.application.dtos import (
    ConsultarSaldoInput,
    CriarContaInput,
    ListarContasInput,
)
from nubank_startup.domain.exceptions import ContaNaoEncontradaException, DomainException


class CriarContaView(APIView):
    """View async para criar uma nova conta."""

    @extend_schema(
        request=CriarContaSerializer,
        responses={201: CriarContaResponseSerializer},
        tags=["Contas"],
        summary="Criar nova conta",
        description="Cria uma nova conta bancária com saldo inicial de R$ 1.000.000,00.",
    )
    async def post(self, request: Request) -> Response:
        # Valida entrada
        serializer = CriarContaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        # Monta o DTO de entrada
        input_dto = CriarContaInput(
            cpf=data["cpf"],
            nome_titular=data["nome_titular"],
        )

        # Cria e executa o use case via container
        use_case = container.criar_conta_use_case(input_dto=input_dto)

        try:
            await use_case.run()
        except DomainException as e:
            return Response(
                {"detail": e.message},
                status=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        # Retorna resposta
        response_serializer = CriarContaResponseSerializer(
            data=use_case.output_dto.model_dump()
        )
        response_serializer.is_valid()

        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class ListarContasView(APIView):
    """View async para listar contas com paginação."""

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="skip",
                type=int,
                location=OpenApiParameter.QUERY,
                description="Número de registros para pular",
                default=0,
            ),
            OpenApiParameter(
                name="limit",
                type=int,
                location=OpenApiParameter.QUERY,
                description="Número máximo de registros para retornar",
                default=100,
            ),
        ],
        responses={200: ListarContasResponseSerializer},
        tags=["Contas"],
        summary="Listar contas",
        description="Lista todas as contas com paginação.",
    )
    async def get(self, request: Request) -> Response:
        # Valida query params
        serializer = ListarContasQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        # Monta o DTO de entrada
        input_dto = ListarContasInput(
            skip=data["skip"],
            limit=data["limit"],
        )

        # Cria e executa o use case via container
        use_case = container.listar_contas_use_case(input_dto=input_dto)
        await use_case.run()

        # Converte output para dict serializável
        output_data = {
            "contas": [conta.model_dump() for conta in use_case.output_dto.contas],
            "total": use_case.output_dto.total,
        }

        # Retorna resposta
        response_serializer = ListarContasResponseSerializer(data=output_data)
        response_serializer.is_valid()

        return Response(response_serializer.data, status=status.HTTP_200_OK)


class ConsultarSaldoView(APIView):
    """View async para consultar saldo de uma conta."""

    @extend_schema(
        responses={
            200: ConsultarSaldoResponseSerializer,
            404: {"description": "Conta não encontrada"},
        },
        tags=["Contas"],
        summary="Consultar saldo",
        description="Consulta o saldo de uma conta específica.",
    )
    async def get(self, request: Request, conta_id: UUID) -> Response:
        # Monta o DTO de entrada
        input_dto = ConsultarSaldoInput(conta_id=conta_id)

        # Cria e executa o use case via container
        use_case = container.consultar_saldo_use_case(input_dto=input_dto)

        try:
            await use_case.run()
        except ContaNaoEncontradaException as e:
            return Response(
                {"detail": e.message},
                status=status.HTTP_404_NOT_FOUND,
            )
        except DomainException as e:
            return Response(
                {"detail": e.message},
                status=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        # Retorna resposta
        response_serializer = ConsultarSaldoResponseSerializer(
            data=use_case.output_dto.model_dump()
        )
        response_serializer.is_valid()

        return Response(response_serializer.data, status=status.HTTP_200_OK)
