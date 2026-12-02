"""Rutas de las páginas web de turismo."""
from django.contrib.auth import views as auth_views
from django.urls import path

from . import views


app_name = "turismo"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("catalogo/", views.catalogo, name="catalogo"),
    path("experiencia/<int:experiencia_id>/", views.detalle_experiencia, name="detalle_experiencia"),
    path("experiencia/<int:experiencia_id>/reservar/", views.reservar, name="reservar"),
    path("mis-reservas/", views.mis_reservas, name="mis_reservas"),
    path("reserva/<int:reserva_id>/cancelar/", views.cancelar_reserva, name="cancelar_reserva"),
    path("ingresar/", views.iniciar_sesion, name="login"),
    path("salir/", auth_views.LogoutView.as_view(), name="logout"),
]
