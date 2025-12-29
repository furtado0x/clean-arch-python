from django.contrib import admin

from nubank_startup.adapters.django.models.conta_model import ChavePixModel, ContaModel
from nubank_startup.adapters.django.models.transacao_model import TransacaoModel


class ChavePixInline(admin.TabularInline):
    """Inline para exibir chaves PIX na conta."""

    model = ChavePixModel
    extra = 0
    readonly_fields = ("id", "created_at")


@admin.register(ContaModel)
class ContaAdmin(admin.ModelAdmin):
    """Admin para Conta."""

    list_display = ("numero", "agencia", "saldo", "status", "created_at")
    list_filter = ("status", "agencia")
    search_fields = ("numero", "usuario_id")
    readonly_fields = ("id", "created_at", "updated_at")
    inlines = [ChavePixInline]

    fieldsets = (
        (None, {"fields": ("id", "numero", "agencia", "usuario_id")}),
        ("Saldo e Limites", {"fields": ("saldo", "limite_pix_diario")}),
        ("Status", {"fields": ("status",)}),
        ("Datas", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(ChavePixModel)
class ChavePixAdmin(admin.ModelAdmin):
    """Admin para Chave PIX."""

    list_display = ("valor", "tipo", "conta", "created_at")
    list_filter = ("tipo",)
    search_fields = ("valor", "conta__numero")
    readonly_fields = ("id", "created_at")


@admin.register(TransacaoModel)
class TransacaoAdmin(admin.ModelAdmin):
    """Admin para Transação."""

    list_display = ("id", "tipo", "valor", "status", "data_criacao")
    list_filter = ("tipo", "status")
    search_fields = ("conta_origem_id", "conta_destino_id", "chave_pix_destino")
    readonly_fields = ("id", "data_criacao", "data_efetivacao")
    date_hierarchy = "data_criacao"

    fieldsets = (
        (None, {"fields": ("id", "tipo", "status")}),
        ("Valores", {"fields": ("valor", "descricao")}),
        ("Contas", {"fields": ("conta_origem_id", "conta_destino_id")}),
        ("PIX", {"fields": ("chave_pix_destino", "tipo_chave_pix")}),
        ("Datas", {"fields": ("data_criacao", "data_efetivacao")}),
        ("Estorno", {"fields": ("transacao_original",)}),
    )
