"""
Configuração de testes para adapters Django e FastAPI.
"""

import os

import django
from django.conf import settings


def configure_django_settings():
    """Configura Django settings para testes."""
    if settings.configured:
        return

    settings.configure(
        DEBUG=True,
        DATABASES={
            "default": {
                "ENGINE": "django.db.backends.postgresql",
                "NAME": os.getenv("POSTGRES_DB", "nubank_startup"),
                "USER": os.getenv("POSTGRES_USER", "nubank"),
                "PASSWORD": os.getenv("POSTGRES_PASSWORD", "nubank123"),
                "HOST": os.getenv("POSTGRES_HOST", "localhost"),
                "PORT": os.getenv("POSTGRES_PORT", "5432"),
            }
        },
        INSTALLED_APPS=[
            "django.contrib.contenttypes",
            "django.contrib.auth",
            "rest_framework",
            "nubank_startup.adapters.django.apps.DjangoAdapterConfig",
        ],
        ROOT_URLCONF="nubank_startup.adapters.django.urls",
        REST_FRAMEWORK={
            "DEFAULT_PARSER_CLASSES": [
                "rest_framework.parsers.JSONParser",
            ],
        },
        DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
        USE_TZ=True,
    )
    django.setup()


# Configura Django ao importar o módulo
configure_django_settings()


def pytest_configure(config):
    """Configuração do pytest para Django."""
    # Registra o marker django_db
    config.addinivalue_line(
        "markers", "django_db: mark test to use django database"
    )
