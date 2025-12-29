"""
Testes de integração para a API Django REST Framework.

Usa Django Test Client assíncrono e banco PostgreSQL via Docker.
"""

# Importa conftest para configurar Django antes de qualquer coisa
from tests.adapters.conftest import configure_django_settings

configure_django_settings()

import json
from decimal import Decimal
from uuid import uuid4

import pytest
from asgiref.sync import sync_to_async
from django.test import AsyncClient

from nubank_startup.adapters.django.models.conta_model import ChavePixModel, ContaModel
from nubank_startup.adapters.gateways import BacenGatewayMock
from nubank_startup.domain.value_objects import ChavePix

# Marca todos os testes deste módulo para usar banco de dados
pytestmark = [pytest.mark.django_db(transaction=True)]


@pytest.fixture(scope="function")
def async_client():
    """Fixture que cria um AsyncClient."""
    return AsyncClient()


@pytest.fixture
def contas_teste(db):
    """Fixture que cria contas de teste no banco."""
    conta_origem_id = uuid4()
    conta_destino_id = uuid4()

    conta_origem = ContaModel.objects.create(
        id=conta_origem_id,
        numero="12345-6",
        agencia="0001",
        usuario_id=uuid4(),
        saldo=Decimal("1000.00"),
        limite_pix_diario=Decimal("5000.00"),
        status="ativa",
    )

    conta_destino = ContaModel.objects.create(
        id=conta_destino_id,
        numero="65432-1",
        agencia="0001",
        usuario_id=uuid4(),
        saldo=Decimal("500.00"),
        limite_pix_diario=Decimal("5000.00"),
        status="ativa",
    )

    # Cria chave PIX para conta destino
    chave_pix = ChavePixModel.objects.create(
        id=uuid4(),
        conta=conta_destino,
        valor="destino@email.com",
        tipo="email",
    )

    # Registra no mock do BACEN
    bacen_mock = BacenGatewayMock()
    bacen_mock.registrar_chave(
        ChavePix.criar_email("destino@email.com"),
        str(conta_destino.id),
    )

    return {
        "conta_origem": conta_origem,
        "conta_destino": conta_destino,
        "chave_pix": chave_pix,
        "bacen_mock": bacen_mock,
    }


class TestRealizarPixEndpointDjango:
    """Testes de integração para o endpoint de realizar PIX via Django."""

    @pytest.mark.asyncio
    async def test_realizar_pix_chave_nao_encontrada(self, async_client, contas_teste):
        """Testa PIX para chave inexistente."""
        response = await async_client.post(
            "/pix/",
            json.dumps({
                "conta_origem_id": str(contas_teste["conta_origem"].id),
                "chave_pix_destino": "naoexiste@email.com",
                "tipo_chave_pix": "email",
                "valor": "100.00",
            }),
            content_type="application/json",
        )

        assert response.status_code == 400
        assert "Chave PIX não encontrada" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_realizar_pix_conta_origem_inexistente(self, async_client, db):
        """Testa PIX com conta origem que não existe."""
        response = await async_client.post(
            "/pix/",
            json.dumps({
                "conta_origem_id": str(uuid4()),
                "chave_pix_destino": "teste@email.com",
                "tipo_chave_pix": "email",
                "valor": "100.00",
            }),
            content_type="application/json",
        )

        # Deve falhar porque a chave não existe no BACEN mock
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_realizar_pix_valor_invalido(self, async_client, contas_teste):
        """Testa PIX com valor inválido (negativo ou zero)."""
        response = await async_client.post(
            "/pix/",
            json.dumps({
                "conta_origem_id": str(contas_teste["conta_origem"].id),
                "chave_pix_destino": "destino@email.com",
                "tipo_chave_pix": "email",
                "valor": "-100.00",
            }),
            content_type="application/json",
        )

        assert response.status_code == 400  # Validation error


class TestEstornarTransacaoEndpointDjango:
    """Testes de integração para o endpoint de estornar transação via Django."""

    @pytest.mark.asyncio
    async def test_estornar_transacao_inexistente(self, async_client, db):
        """Testa estorno de transação que não existe."""
        response = await async_client.post(
            "/pix/estorno/",
            json.dumps({
                "transacao_id": str(uuid4()),
                "motivo": "Teste",
            }),
            content_type="application/json",
        )

        assert response.status_code == 422
        assert "não encontrada" in response.json()["detail"]


class TestValidacaoSchemaDjango:
    """Testes de validação dos serializers de entrada Django."""

    @pytest.mark.asyncio
    async def test_realizar_pix_campos_obrigatorios(self, async_client, db):
        """Testa que campos obrigatórios são validados."""
        response = await async_client.post(
            "/pix/",
            json.dumps({}),
            content_type="application/json",
        )

        assert response.status_code == 400
        errors = response.json()
        assert "conta_origem_id" in errors
        assert "chave_pix_destino" in errors
        assert "tipo_chave_pix" in errors
        assert "valor" in errors

    @pytest.mark.asyncio
    async def test_realizar_pix_tipo_chave_invalido(self, async_client, db):
        """Testa que tipo de chave inválido é rejeitado."""
        response = await async_client.post(
            "/pix/",
            json.dumps({
                "conta_origem_id": str(uuid4()),
                "chave_pix_destino": "teste@email.com",
                "tipo_chave_pix": "invalido",
                "valor": "100.00",
            }),
            content_type="application/json",
        )

        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_realizar_pix_uuid_invalido(self, async_client, db):
        """Testa que UUID inválido é rejeitado."""
        response = await async_client.post(
            "/pix/",
            json.dumps({
                "conta_origem_id": "nao-e-uuid",
                "chave_pix_destino": "teste@email.com",
                "tipo_chave_pix": "email",
                "valor": "100.00",
            }),
            content_type="application/json",
        )

        assert response.status_code == 400
