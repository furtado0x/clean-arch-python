"""
Testes de integração para os endpoints de Conta.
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
from nubank_startup.adapters.fastapi.models.conta_model import ContaModel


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
    Base.metadata.create_all(bind=engine)

    # Override do session_factory no container para usar banco de testes
    with container.session_factory.override(TestingSessionLocal):
        with TestClient(app) as test_client:
            yield test_client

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
def conta_existente(db_session):
    """Fixture que cria uma conta de teste no banco."""
    conta = ContaModel(
        id=str(uuid4()),
        numero="12345-6",
        agencia="0001",
        usuario_id=str(uuid4()),
        saldo=Decimal("1500.00"),
        limite_pix_diario=Decimal("5000.00"),
        status="ativa",
    )
    db_session.add(conta)
    db_session.commit()
    db_session.refresh(conta)
    return conta


class TestCriarContaEndpoint:
    """Testes de integração para o endpoint de criar conta."""

    def test_criar_conta_sucesso(self, client):
        """Testa criação de conta com sucesso."""
        response = client.post(
            "/api/v1/contas/",
            json={
                "cpf": "12345678901",
                "nome_titular": "João Silva",
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert "numero" in data
        assert data["agencia"] == "0001"
        assert data["saldo"] == "R$ 1.000.000,00"
        assert data["status"] == "ativa"
        assert "chave_pix" in data
        assert len(data["chave_pix"]) == 36  # UUID format
        assert "created_at" in data

    def test_criar_conta_cpf_invalido_curto(self, client):
        """Testa criação de conta com CPF muito curto."""
        response = client.post(
            "/api/v1/contas/",
            json={
                "cpf": "123456",
                "nome_titular": "João Silva",
            },
        )

        assert response.status_code == 422

    def test_criar_conta_cpf_invalido_com_letras(self, client):
        """Testa criação de conta com CPF contendo letras."""
        response = client.post(
            "/api/v1/contas/",
            json={
                "cpf": "1234567890a",
                "nome_titular": "João Silva",
            },
        )

        assert response.status_code == 422

    def test_criar_conta_nome_muito_curto(self, client):
        """Testa criação de conta com nome muito curto."""
        response = client.post(
            "/api/v1/contas/",
            json={
                "cpf": "12345678901",
                "nome_titular": "A",
            },
        )

        assert response.status_code == 422

    def test_criar_conta_campos_obrigatorios(self, client):
        """Testa que campos obrigatórios são validados."""
        response = client.post("/api/v1/contas/", json={})

        assert response.status_code == 422
        errors = response.json()["detail"]
        campos_faltando = [e["loc"][-1] for e in errors]
        assert "cpf" in campos_faltando
        assert "nome_titular" in campos_faltando


class TestConsultarSaldoEndpoint:
    """Testes de integração para o endpoint de consultar saldo."""

    def test_consultar_saldo_sucesso(self, client, conta_existente):
        """Testa consulta de saldo com sucesso."""
        response = client.get(f"/api/v1/contas/{conta_existente.id}/saldo")

        assert response.status_code == 200
        data = response.json()
        assert data["conta_id"] == conta_existente.id
        assert data["numero"] == "12345-6"
        assert data["saldo"] == "R$ 1.500,00"
        assert "updated_at" in data

    def test_consultar_saldo_conta_inexistente(self, client):
        """Testa consulta de saldo de conta inexistente."""
        conta_id = str(uuid4())
        response = client.get(f"/api/v1/contas/{conta_id}/saldo")

        assert response.status_code == 404
        assert "Conta não encontrada" in response.json()["detail"]

    def test_consultar_saldo_uuid_invalido(self, client):
        """Testa consulta de saldo com UUID inválido."""
        response = client.get("/api/v1/contas/nao-e-uuid/saldo")

        assert response.status_code == 422


class TestListarContasEndpoint:
    """Testes de integração para o endpoint de listar contas."""

    def test_listar_contas_vazio(self, client):
        """Testa listagem quando não há contas."""
        response = client.get("/api/v1/contas/")

        assert response.status_code == 200
        data = response.json()
        assert data["contas"] == []
        assert data["total"] == 0

    def test_listar_contas_com_dados(self, client, conta_existente):
        """Testa listagem com uma conta existente."""
        response = client.get("/api/v1/contas/")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["contas"]) == 1
        assert data["contas"][0]["id"] == conta_existente.id
        assert data["contas"][0]["numero"] == "12345-6"
        assert data["contas"][0]["saldo"] == "R$ 1.500,00"

    def test_listar_contas_paginacao(self, client, db_session):
        """Testa paginação da listagem."""
        # Cria 3 contas
        for i in range(3):
            conta = ContaModel(
                id=str(uuid4()),
                numero=f"1000{i}-{i}",
                agencia="0001",
                usuario_id=str(uuid4()),
                saldo=Decimal("100.00"),
                limite_pix_diario=Decimal("5000.00"),
                status="ativa",
            )
            db_session.add(conta)
        db_session.commit()

        # Testa limit
        response = client.get("/api/v1/contas/?limit=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["contas"]) == 2
        assert data["total"] == 3

        # Testa skip
        response = client.get("/api/v1/contas/?skip=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["contas"]) == 1
        assert data["total"] == 3
