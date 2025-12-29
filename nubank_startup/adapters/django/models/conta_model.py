import uuid

from django.db import models


def generate_uuid():
    """Gera um UUID como string."""
    return str(uuid.uuid4())


class ContaModel(models.Model):
    """
    Model Django para persistência de Conta.

    Este é um modelo anêmico - apenas dados, sem lógica de negócio.
    A lógica de negócio fica na entidade de domínio.

    Nota: Usa CharField para IDs para manter compatibilidade com o schema
    criado pelo SQLAlchemy (FastAPI) que usa VARCHAR(36).
    """

    class Status(models.TextChoices):
        ATIVA = "ativa", "Ativa"
        BLOQUEADA = "bloqueada", "Bloqueada"
        ENCERRADA = "encerrada", "Encerrada"

    id = models.CharField(max_length=36, primary_key=True, default=generate_uuid, editable=False)
    numero = models.CharField(max_length=20, unique=True)
    agencia = models.CharField(max_length=10, default="0001")
    usuario_id = models.CharField(max_length=36, db_index=True)
    saldo = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    limite_pix_diario = models.DecimalField(max_digits=15, decimal_places=2, default=5000)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ATIVA)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "contas"
        verbose_name = "Conta"
        verbose_name_plural = "Contas"

    def __str__(self) -> str:
        return f"Conta {self.numero} - Ag {self.agencia}"


class ChavePixModel(models.Model):
    """Model para chaves PIX associadas a uma conta."""

    class TipoChave(models.TextChoices):
        CPF = "cpf", "CPF"
        EMAIL = "email", "E-mail"
        TELEFONE = "telefone", "Telefone"
        ALEATORIA = "aleatoria", "Aleatória"

    id = models.CharField(max_length=36, primary_key=True, default=generate_uuid, editable=False)
    conta = models.ForeignKey(ContaModel, on_delete=models.CASCADE, related_name="chaves_pix")
    valor = models.CharField(max_length=255, unique=True)
    tipo = models.CharField(max_length=20, choices=TipoChave.choices)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "chaves_pix"
        verbose_name = "Chave PIX"
        verbose_name_plural = "Chaves PIX"

    def __str__(self) -> str:
        return f"{self.tipo}: {self.valor}"
