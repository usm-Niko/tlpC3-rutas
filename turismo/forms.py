"""Formularios usados por las páginas HTML."""
from django import forms

from .models import Reserva


class ReservaForm(forms.ModelForm):
    """El usuario escribe solo la cantidad; la vista asigna usuario y experiencia."""

    class Meta:
        model = Reserva
        fields = ("cantidad_participantes",)
        labels = {"cantidad_participantes": "Cantidad de participantes"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["cantidad_participantes"].widget.attrs.update(
            {"class": "form-control", "min": 1}
        )
