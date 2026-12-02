"""Rutas principales: Admin y páginas de la aplicación turismo."""
from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("turismo.urls")),
]
