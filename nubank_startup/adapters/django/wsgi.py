"""
WSGI config para o projeto Django.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "nubank_startup.adapters.django.settings")

application = get_wsgi_application()
