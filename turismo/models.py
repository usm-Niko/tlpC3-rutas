"""Tablas y reglas principales de la aplicación."""
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Sum
from django.templatetags.static import static
from django.utils import timezone


class Categoria(models.Model):
    """Tipo de experiencia deportiva: historia, museo, familiar, etc."""

    nombre = models.CharField(max_length=80, unique=True)
    descripcion = models.TextField(blank=True)

    class Meta:
        ordering = ["nombre"]
        verbose_name = "categoría"
        verbose_name_plural = "categorías"

    def __str__(self):
        return self.nombre


class Experiencia(models.Model):
    """Tour, visita guiada o recorrido relacionado con un estadio."""

    nombre = models.CharField(max_length=120)
    descripcion = models.TextField()
    ubicacion = models.CharField(max_length=150, help_text="Estadio, comuna y ciudad")
    latitud = models.DecimalField(max_digits=8, decimal_places=5)
    longitud = models.DecimalField(max_digits=8, decimal_places=5)
    imagen = models.URLField(blank=True, help_text="URL pública de la imagen. Los tours demo ya traen una foto.")
    imagen_local = models.CharField(max_length=100, blank=True, editable=False)
    fecha = models.DateField()
    duracion_minutos = models.PositiveIntegerField(default=90)
    precio_por_persona = models.DecimalField(max_digits=10, decimal_places=2)
    capacidad_maxima = models.PositiveIntegerField()
    publicada = models.BooleanField(default=False)
    categorias = models.ManyToManyField(Categoria, related_name="experiencias")

    class Meta:
        ordering = ["fecha", "nombre"]
        verbose_name = "experiencia"
        verbose_name_plural = "experiencias"

    def __str__(self):
        return f"{self.nombre} - {self.fecha}"

    def clean(self):
        if not (self.imagen or self.imagen_local):
            raise ValidationError({"imagen": "Ingresa la URL de una imagen para esta experiencia."})

    @property
    def url_imagen(self):
        """La URL configurada en Admin tiene prioridad sobre la foto del proyecto."""
        if self.imagen:
            return self.imagen
        return static(self.imagen_local) if self.imagen_local else ""

    @property
    def cupos_reservados(self):
        """Las reservas canceladas ya no ocupan cupos."""
        total = self.reservas.filter(estado=Reserva.Estado.ACTIVA).aggregate(
            total=Sum("cantidad_participantes")
        )["total"]
        return total or 0

    @property
    def cupos_disponibles(self):
        """Se calcula, no se guarda: capacidad máxima menos reservas activas."""
        return max(self.capacidad_maxima - self.cupos_reservados, 0)


class Reserva(models.Model):
    """Reserva que un usuario hace para una experiencia."""

    class Estado(models.TextChoices):
        ACTIVA = "ACTIVA", "Activa"
        CANCELADA = "CANCELADA", "Cancelada"

    cliente = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reservas")
    experiencia = models.ForeignKey(Experiencia, on_delete=models.CASCADE, related_name="reservas")
    cantidad_participantes = models.PositiveIntegerField()
    costo_total = models.DecimalField(max_digits=10, decimal_places=2, editable=False)
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.ACTIVA)
    creada_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creada_en"]
        verbose_name = "reserva"
        verbose_name_plural = "reservas"

    def __str__(self):
        return f"{self.cliente.username} - {self.experiencia.nombre}"

    def clean(self):
        """Reglas de reserva que se aplican también desde Django Admin."""
        if not self.experiencia_id:
            return

        errores = {}
        if not self.experiencia.publicada:
            errores["experiencia"] = "No se puede reservar una experiencia no publicada."
        if self.experiencia.fecha < timezone.localdate():
            errores["experiencia"] = "No se puede reservar una experiencia que ya ocurrió."
        if self.cantidad_participantes <= 0:
            errores["cantidad_participantes"] = "La cantidad debe ser mayor que cero."
        else:
            reservas_activas = self.experiencia.reservas.filter(estado=self.Estado.ACTIVA)
            if self.pk:
                reservas_activas = reservas_activas.exclude(pk=self.pk)
            ocupados = reservas_activas.aggregate(total=Sum("cantidad_participantes"))["total"] or 0
            disponibles = self.experiencia.capacidad_maxima - ocupados
            if self.cantidad_participantes > disponibles:
                errores["cantidad_participantes"] = f"Solo quedan {max(disponibles, 0)} cupos disponibles."

        if errores:
            raise ValidationError(errores)

    def save(self, *args, **kwargs):
        # El costo siempre se calcula en el servidor.
        if self.experiencia_id:
            self.costo_total = self.experiencia.precio_por_persona * Decimal(self.cantidad_participantes)
        super().save(*args, **kwargs)
