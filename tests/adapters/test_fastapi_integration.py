"""
Testes de integração para a API FastAPI.

Usa TestClient do FastAPI e banco PostgreSQL via Docker.
"""

import os
from decimal import Decimal
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from nubank_startup.adapters.fastapi.app import app
from nubank_startup.adapters.fastapi.containers import container
from nubank_startup.adapters.fastapi.models.base import Base
from nubank_startup.adapters.fastapi.models.conta_model import ChavePixModel, ContaModel
from nubank_startup.adapters.gateways import BacenGatewayMock
from nubank_startup.domain.value_objects import ChavePix


def get_test_database_url() -> str:
    """Retorna a URL do banco PostgreSQL para testes."""
    return os.getenv(
        "DATABASE_URL",
        "postgresql://nubank:nubank123@localhost:5432/nubank_startup"
    )


SQLALCHEMY_DATABASE_URL = get_test_database_url()

engine = create_engine(SQLALCHEMY_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def client():
    """Fixture que cria um TestClient e configura o banco para cada teste."""
    # Cria as tabelas
    Base.metadata.create_all(bind=engine)

    # Override do session_factory no container para usar banco de testes
    with container.session_factory.override(TestingSessionLocal):
        with TestClient(app) as test_client:
            yield test_client

    # Limpa as tabelas após cada teste
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session():
    """Fixture para obter uma sessão do banco de testes."""
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def contas_teste(db_session):
    """Fixture que cria contas de teste no banco."""
    conta_origem = ContaModel(
        id=str(uuid4()),
        numero="12345-6",
        agencia="0001",
        usuario_id=str(uuid4()),
        saldo=Decimal("1000.00"),
        limite_pix_diario=Decimal("5000.00"),
        status="ativa",
    )

    conta_destino = ContaModel(
        id=str(uuid4()),
        numero="65432-1",
        agencia="0001",
        usuario_id=str(uuid4()),
        saldo=Decimal("500.00"),
        limite_pix_diario=Decimal("5000.00"),
        status="ativa",
    )

    # Cria chave PIX para conta destino
    chave_pix = ChavePixModel(
        id=str(uuid4()),
        conta_id=conta_destino.id,
        valor="destino@email.com",
        tipo="email",
    )

    db_session.add_all([conta_origem, conta_destino, chave_pix])
    db_session.commit()

    # Registra no mock do BACEN
    bacen_mock = BacenGatewayMock()
    bacen_mock.registrar_chave(
        ChavePix.criar_email("destino@email.com"),
        conta_destino.id,
    )

    return {
        "conta_origem": conta_origem,
        "conta_destino": conta_destino,
        "chave_pix": chave_pix,
        "bacen_mock": bacen_mock,
    }


class TestHealthCheck:
    """Testes do endpoint de health check."""

    def test_health_check(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}


class TestRealizarPixEndpoint:
    """Testes de integração para o endpoint de realizar PIX."""

    def test_realizar_pix_chave_nao_encontrada(self, client, contas_teste):
        """Testa PIX para chave inexistente."""
        response = client.post(
            "/api/v1/pix/",
            json={
                "conta_origem_id": contas_teste["conta_origem"].id,
                "chave_pix_destino": "naoexiste@email.com",
                "tipo_chave_pix": "email",
                "valor": "100.00",
            },
        )

        assert response.status_code == 400
        assert "Chave PIX não encontrada" in response.json()["detail"]

    def test_realizar_pix_conta_origem_inexistente(self, client):
        """Testa PIX com conta origem que não existe."""
        response = client.post(
            "/api/v1/pix/",
            json={
                "conta_origem_id": str(uuid4()),
                "chave_pix_destino": "teste@email.com",
                "tipo_chave_pix": "email",
                "valor": "100.00",
            },
        )

        # Deve falhar porque a chave não existe no BACEN mock
        assert response.status_code == 400

    def test_realizar_pix_valor_invalido(self, client, contas_teste):
        """Testa PIX com valor inválido (negativo ou zero)."""
        response = client.post(
            "/api/v1/pix/",
            json={
                "conta_origem_id": contas_teste["conta_origem"].id,
                "chave_pix_destino": "destino@email.com",
                "tipo_chave_pix": "email",
                "valor": "-100.00",
            },
        )

        assert response.status_code == 422  # Validation error


class TestEstornarTransacaoEndpoint:
    """Testes de integração para o endpoint de estornar transação."""

    def test_estornar_transacao_inexistente(self, client):
        """Testa estorno de transação que não existe."""
        response = client.post(
            "/api/v1/pix/estorno",
            json={
                "transacao_id": str(uuid4()),
                "motivo": "Teste",
            },
        )

        assert response.status_code == 422
        assert "não encontrada" in response.json()["detail"]


class TestValidacaoSchema:
    """Testes de validação dos schemas de entrada."""

    def test_realizar_pix_campos_obrigatorios(self, client):
        """Testa que campos obrigatórios são validados."""
        response = client.post("/api/v1/pix/", json={})

        assert response.status_code == 422
        errors = response.json()["detail"]
        campos_faltando = [e["loc"][-1] for e in errors]
        assert "conta_origem_id" in campos_faltando
        assert "chave_pix_destino" in campos_faltando
        assert "tipo_chave_pix" in campos_faltando
        assert "valor" in campos_faltando

    def test_realizar_pix_tipo_chave_invalido(self, client):
        """Testa que tipo de chave inválido é rejeitado."""
        response = client.post(
            "/api/v1/pix/",
            json={
                "conta_origem_id": str(uuid4()),
                "chave_pix_destino": "teste@email.com",
                "tipo_chave_pix": "invalido",
                "valor": "100.00",
            },
        )

        assert response.status_code == 422

    def test_realizar_pix_uuid_invalido(self, client):
        """Testa que UUID inválido é rejeitado."""
        response = client.post(
            "/api/v1/pix/",
            json={
                "conta_origem_id": "nao-e-uuid",
                "chave_pix_destino": "teste@email.com",
                "tipo_chave_pix": "email",
                "valor": "100.00",
            },
        )

        assert response.status_code == 422
