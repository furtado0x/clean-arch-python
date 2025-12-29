from django.apps import AppConfig


class DjangoAdapterConfig(AppConfig):
    """Configuração do app Django para adapters."""

    name = "nubank_startup.adapters.django"
    label = "nubank_django"
    verbose_name = "NuBank Startup Django Adapter"
