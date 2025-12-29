from rest_framework import serializers


class CriarContaSerializer(serializers.Serializer):
    """Serializer para entrada do endpoint de criar conta."""

    cpf = serializers.CharField(min_length=11, max_length=11)
    nome_titular = serializers.CharField(min_length=2, max_length=100)


class CriarContaResponseSerializer(serializers.Serializer):
    """Serializer para resposta do endpoint de criar conta."""

    id = serializers.UUIDField()
    numero = serializers.CharField()
    agencia = serializers.CharField()
    saldo = serializers.CharField()
    status = serializers.CharField()
    chave_pix = serializers.CharField()
    created_at = serializers.DateTimeField()


class ListarContasQuerySerializer(serializers.Serializer):
    """Serializer para query params do endpoint de listar contas."""

    skip = serializers.IntegerField(default=0, min_value=0)
    limit = serializers.IntegerField(default=100, min_value=1, max_value=1000)


class ContaResumoSerializer(serializers.Serializer):
    """Serializer para resumo de uma conta na listagem."""

    id = serializers.UUIDField()
    numero = serializers.CharField()
    agencia = serializers.CharField()
    saldo = serializers.CharField()
    status = serializers.CharField()
    chave_pix = serializers.CharField(allow_null=True)
    created_at = serializers.DateTimeField()


class ListarContasResponseSerializer(serializers.Serializer):
    """Serializer para resposta do endpoint de listar contas."""

    contas = ContaResumoSerializer(many=True)
    total = serializers.IntegerField()


class ConsultarSaldoResponseSerializer(serializers.Serializer):
    """Serializer para resposta do endpoint de consultar saldo."""

    conta_id = serializers.UUIDField()
    numero = serializers.CharField()
    saldo = serializers.CharField()
    updated_at = serializers.DateTimeField()
