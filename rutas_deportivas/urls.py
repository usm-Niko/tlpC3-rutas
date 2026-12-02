"""Rutas disponibles en la etapa 1: solo Django Admin."""
from django.contrib import admin
from django.urls import path


urlpatterns = [
    path("admin/", admin.site.urls),
]
