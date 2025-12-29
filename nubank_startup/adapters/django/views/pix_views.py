from adrf.views import APIView
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response

from nubank_startup.adapters.django.containers import container
from nubank_startup.adapters.django.serializers.pix_serializers import (
    EstornarTransacaoResponseSerializer,
    EstornarTransacaoSerializer,
    RealizarPixResponseSerializer,
    RealizarPixSerializer,
)
from nubank_startup.application.dtos import EstornarTransacaoInput, RealizarPixInput
from nubank_startup.application.use_cases import StopUseCaseException
from nubank_startup.domain.exceptions import DomainException
from nubank_startup.domain.value_objects import ChavePix, TipoChavePix


class RealizarPixView(APIView):
    """View async para realizar transferência PIX."""

    @extend_schema(
        request=RealizarPixSerializer,
        responses={201: RealizarPixResponseSerializer},
        tags=["PIX"],
        summary="Realizar transferência PIX",
        description="Realiza uma transferência PIX entre contas.",
    )
    async def post(self, request: Request) -> Response:
        # Valida entrada
        serializer = RealizarPixSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        # Monta o DTO de entrada
        chave_pix = ChavePix(
            valor=data["chave_pix_destino"],
            tipo=TipoChavePix(data["tipo_chave_pix"]),
        )

        input_dto = RealizarPixInput(
            conta_origem_id=data["conta_origem_id"],
            chave_pix_destino=chave_pix,
            valor=data["valor"],
            descricao=data.get("descricao"),
        )

        # Cria e executa o use case via container
        use_case = container.realizar_pix_use_case(input_dto=input_dto)

        try:
            await use_case.run()
        except StopUseCaseException as e:
            return Response(
                {"detail": e.message},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except DomainException as e:
            return Response(
                {"detail": e.message},
                status=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        # Retorna resposta
        response_serializer = RealizarPixResponseSerializer(
            data=use_case.output_dto.model_dump()
        )
        response_serializer.is_valid()

        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class EstornarTransacaoView(APIView):
    """View async para estornar uma transação PIX."""

    @extend_schema(
        request=EstornarTransacaoSerializer,
        responses={201: EstornarTransacaoResponseSerializer},
        tags=["PIX"],
        summary="Estornar transação PIX",
        description="Estorna uma transação PIX existente.",
    )
    async def post(self, request: Request) -> Response:
        # Valida entrada
        serializer = EstornarTransacaoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        # Monta o DTO de entrada
        input_dto = EstornarTransacaoInput(
            transacao_id=data["transacao_id"],
            motivo=data.get("motivo"),
        )

        # Cria e executa o use case via container
        use_case = container.estornar_transacao_use_case(input_dto=input_dto)

        try:
            await use_case.run()
        except StopUseCaseException as e:
            return Response(
                {"detail": e.message},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except DomainException as e:
            return Response(
                {"detail": e.message},
                status=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        # Retorna resposta
        response_serializer = EstornarTransacaoResponseSerializer(
            data=use_case.output_dto.model_dump()
        )
        response_serializer.is_valid()

        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
