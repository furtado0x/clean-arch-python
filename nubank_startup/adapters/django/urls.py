from django.urls import path

from nubank_startup.adapters.django.views.conta_views import (
    ConsultarSaldoView,
    CriarContaView,
    ListarContasView,
)
from nubank_startup.adapters.django.views.pix_views import EstornarTransacaoView, RealizarPixView

urlpatterns = [
    # Conta endpoints
    path("contas/", CriarContaView.as_view(), name="criar_conta"),
    path("contas/lista/", ListarContasView.as_view(), name="listar_contas"),
    path("contas/<uuid:conta_id>/saldo/", ConsultarSaldoView.as_view(), name="consultar_saldo"),
    # PIX endpoints
    path("pix/", RealizarPixView.as_view(), name="realizar_pix"),
    path("pix/estorno/", EstornarTransacaoView.as_view(), name="estornar_transacao"),
]
