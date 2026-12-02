"""Configuración WSGI usada por Django al desplegar el proyecto."""
import os

from django.core.wsgi import get_wsgi_application


os.environ.setdefault("DJANGO_SETTINGS_MODULE", "rutas_deportivas.settings")
application = get_wsgi_application()
