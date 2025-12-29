from decimal import Decimal

from rest_framework import serializers


class RealizarPixSerializer(serializers.Serializer):
    """Serializer para entrada do endpoint de realizar PIX."""

    conta_origem_id = serializers.UUIDField()
    chave_pix_destino = serializers.CharField(max_length=255)
    tipo_chave_pix = serializers.ChoiceField(
        choices=["cpf", "email", "telefone", "aleatoria"]
    )
    valor = serializers.DecimalField(max_digits=15, decimal_places=2, min_value=Decimal("0.01"))
    descricao = serializers.CharField(max_length=255, required=False, allow_blank=True)


class RealizarPixResponseSerializer(serializers.Serializer):
    """Serializer para resposta do endpoint de realizar PIX."""

    transacao_id = serializers.UUIDField()
    valor = serializers.CharField()
    conta_origem_id = serializers.UUIDField()
    conta_destino_id = serializers.UUIDField()
    chave_pix_destino = serializers.CharField()
    data_efetivacao = serializers.CharField()
    descricao = serializers.CharField(allow_null=True)


class EstornarTransacaoSerializer(serializers.Serializer):
    """Serializer para entrada do endpoint de estornar transação."""

    transacao_id = serializers.UUIDField()
    motivo = serializers.CharField(max_length=255, required=False, allow_blank=True)


class EstornarTransacaoResponseSerializer(serializers.Serializer):
    """Serializer para resposta do endpoint de estornar transação."""

    transacao_estorno_id = serializers.UUIDField()
    transacao_original_id = serializers.UUIDField()
    valor = serializers.CharField()
    conta_origem_id = serializers.UUIDField()
    conta_destino_id = serializers.UUIDField()
    data_estorno = serializers.CharField()
    motivo = serializers.CharField(allow_null=True)
