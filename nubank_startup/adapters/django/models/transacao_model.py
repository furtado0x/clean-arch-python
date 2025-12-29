import uuid

from django.db import models


def generate_uuid():
    """Gera um UUID como string."""
    return str(uuid.uuid4())


class TransacaoModel(models.Model):
    """
    Model Django para persistência de Transação.

    Este é um modelo anêmico - apenas dados, sem lógica de negócio.

    Nota: Usa CharField para IDs para manter compatibilidade com o schema
    criado pelo SQLAlchemy (FastAPI) que usa VARCHAR(36).
    """

    class TipoTransacao(models.TextChoices):
        PIX_ENVIADO = "pix_enviado", "PIX Enviado"
        PIX_RECEBIDO = "pix_recebido", "PIX Recebido"
        ESTORNO = "estorno", "Estorno"

    class StatusTransacao(models.TextChoices):
        PENDENTE = "pendente", "Pendente"
        APROVADA = "aprovada", "Aprovada"
        RECUSADA = "recusada", "Recusada"
        ESTORNADA = "estornada", "Estornada"

    id = models.CharField(max_length=36, primary_key=True, default=generate_uuid, editable=False)
    tipo = models.CharField(max_length=20, choices=TipoTransacao.choices)
    valor = models.DecimalField(max_digits=15, decimal_places=2)
    descricao = models.TextField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=StatusTransacao.choices,
        default=StatusTransacao.PENDENTE,
    )

    conta_origem_id = models.CharField(max_length=36, db_index=True)
    conta_destino_id = models.CharField(max_length=36, db_index=True)
    chave_pix_destino = models.CharField(max_length=255)
    tipo_chave_pix = models.CharField(max_length=20)

    data_criacao = models.DateTimeField(auto_now_add=True)
    data_efetivacao = models.DateTimeField(null=True, blank=True)

    transacao_original = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="estornos",
    )

    class Meta:
        db_table = "transacoes"
        verbose_name = "Transação"
        verbose_name_plural = "Transações"
        ordering = ["-data_criacao"]
        indexes = [
            models.Index(fields=["conta_origem_id", "data_criacao"]),
            models.Index(fields=["conta_destino_id", "data_criacao"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self) -> str:
        return f"{self.tipo} - R$ {self.valor} - {self.status}"
