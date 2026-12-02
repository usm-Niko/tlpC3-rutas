"""Configuración de las tablas visibles en Django Admin."""
from django.contrib import admin

from .models import Categoria, Experiencia, Reserva


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "descripcion")
    search_fields = ("nombre",)


@admin.register(Experiencia)
class ExperienciaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "fecha", "ubicacion", "precio_por_persona", "capacidad_maxima", "publicada")
    list_filter = ("publicada", "fecha", "categorias")
    search_fields = ("nombre", "ubicacion")
    filter_horizontal = ("categorias",)


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ("cliente", "experiencia", "cantidad_participantes", "costo_total", "estado", "creada_en")
    list_filter = ("estado",)
    search_fields = ("cliente__username", "experiencia__nombre")
    readonly_fields = ("costo_total", "creada_en")
