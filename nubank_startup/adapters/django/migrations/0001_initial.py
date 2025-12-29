import uuid

from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="ContaModel",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4, editable=False, primary_key=True, serialize=False
                    ),
                ),
                ("numero", models.CharField(max_length=20, unique=True)),
                ("agencia", models.CharField(default="0001", max_length=10)),
                ("usuario_id", models.UUIDField(db_index=True)),
                ("saldo", models.DecimalField(decimal_places=2, default=0, max_digits=15)),
                (
                    "limite_pix_diario",
                    models.DecimalField(decimal_places=2, default=5000, max_digits=15),
                ),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("ativa", "Ativa"),
                            ("bloqueada", "Bloqueada"),
                            ("encerrada", "Encerrada"),
                        ],
                        default="ativa",
                        max_length=20,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Conta",
                "verbose_name_plural": "Contas",
                "db_table": "contas",
            },
        ),
        migrations.CreateModel(
            name="ChavePixModel",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4, editable=False, primary_key=True, serialize=False
                    ),
                ),
                ("valor", models.CharField(max_length=255, unique=True)),
                (
                    "tipo",
                    models.CharField(
                        choices=[
                            ("cpf", "CPF"),
                            ("email", "E-mail"),
                            ("telefone", "Telefone"),
                            ("aleatoria", "Aleatória"),
                        ],
                        max_length=20,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "conta",
                    models.ForeignKey(
                        on_delete=models.deletion.CASCADE,
                        related_name="chaves_pix",
                        to="nubank_django.contamodel",
                    ),
                ),
            ],
            options={
                "verbose_name": "Chave PIX",
                "verbose_name_plural": "Chaves PIX",
                "db_table": "chaves_pix",
            },
        ),
        migrations.CreateModel(
            name="TransacaoModel",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4, editable=False, primary_key=True, serialize=False
                    ),
                ),
                (
                    "tipo",
                    models.CharField(
                        choices=[
                            ("pix_enviado", "PIX Enviado"),
                            ("pix_recebido", "PIX Recebido"),
                            ("estorno", "Estorno"),
                        ],
                        max_length=20,
                    ),
                ),
                ("valor", models.DecimalField(decimal_places=2, max_digits=15)),
                ("descricao", models.TextField(blank=True, null=True)),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("pendente", "Pendente"),
                            ("aprovada", "Aprovada"),
                            ("recusada", "Recusada"),
                            ("estornada", "Estornada"),
                        ],
                        default="pendente",
                        max_length=20,
                    ),
                ),
                ("conta_origem_id", models.UUIDField(db_index=True)),
                ("conta_destino_id", models.UUIDField(db_index=True)),
                ("chave_pix_destino", models.CharField(max_length=255)),
                ("tipo_chave_pix", models.CharField(max_length=20)),
                ("data_criacao", models.DateTimeField(auto_now_add=True)),
                ("data_efetivacao", models.DateTimeField(blank=True, null=True)),
                (
                    "transacao_original",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=models.deletion.SET_NULL,
                        related_name="estornos",
                        to="nubank_django.transacaomodel",
                    ),
                ),
            ],
            options={
                "verbose_name": "Transação",
                "verbose_name_plural": "Transações",
                "db_table": "transacoes",
                "ordering": ["-data_criacao"],
            },
        ),
        migrations.AddIndex(
            model_name="transacaomodel",
            index=models.Index(
                fields=["conta_origem_id", "data_criacao"],
                name="transacoes_conta_o_a5c7f8_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="transacaomodel",
            index=models.Index(
                fields=["conta_destino_id", "data_criacao"],
                name="transacoes_conta_d_cb2a30_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="transacaomodel",
            index=models.Index(fields=["status"], name="transacoes_status_f8b5d2_idx"),
        ),
    ]
