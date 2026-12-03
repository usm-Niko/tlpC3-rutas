"""Crea datos mínimos para probar el catálogo y las reservas."""
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from turismo.models import Categoria, Experiencia


class Command(BaseCommand):
    help = "Carga categorías, experiencias y una cuenta de cliente de demostración."

    def handle(self, *args, **options):
        historia, _ = Categoria.objects.get_or_create(
            nombre="Historia deportiva",
            defaults={"descripcion": "Museos, trofeos y relatos del fútbol chileno."},
        )
        cancha, _ = Categoria.objects.get_or_create(
            nombre="Experiencia de cancha",
            defaults={"descripcion": "Recorridos por camarines, túneles y terreno de juego."},
        )
        familiar, _ = Categoria.objects.get_or_create(
            nombre="Panorama familiar",
            defaults={"descripcion": "Actividades para visitantes de todas las edades."},
        )

        hoy = timezone.localdate()
        datos = [
            {
                "nombre": "Tour Estadio Nacional",
                "descripcion": "Recorrido guiado por las tribunas, museo y espacios históricos del estadio.",
                "ubicacion": "Estadio Nacional, Ñuñoa, Santiago",
                "latitud": Decimal("-33.46408"),
                "longitud": Decimal("-70.61001"),
                "imagen_local": "turismo/img/nacional.jpg",
                "fecha": hoy + timedelta(days=3),
                "duracion_minutos": 90,
                "precio_por_persona": Decimal("12000"),
                "capacidad_maxima": 25,
                "categorias": [historia, familiar],
            },
            {
                "nombre": "Recorrido Monumental",
                "descripcion": "Conoce camarines, túnel de salida y la historia deportiva del estadio.",
                "ubicacion": "Estadio Monumental, Macul, Santiago",
                "latitud": Decimal("-33.50655"),
                "longitud": Decimal("-70.60585"),
                "imagen_local": "turismo/img/monumental.jpg",
                "fecha": hoy + timedelta(days=7),
                "duracion_minutos": 120,
                "precio_por_persona": Decimal("15000"),
                "capacidad_maxima": 20,
                "categorias": [historia, cancha],
            },
            {
                "nombre": "Visita Estadio Sausalito",
                "descripcion": "Tour costero por el estadio, sus espacios deportivos y su entorno de Viña del Mar.",
                "ubicacion": "Estadio Sausalito, Viña del Mar",
                "latitud": Decimal("-33.02243"),
                "longitud": Decimal("-71.54806"),
                "imagen_local": "turismo/img/sausalito.jpg",
                "fecha": hoy + timedelta(days=20),
                "duracion_minutos": 90,
                "precio_por_persona": Decimal("10000"),
                "capacidad_maxima": 30,
                "categorias": [cancha, familiar],
            },
        ]

        for dato in datos:
            categorias = dato.pop("categorias")
            experiencia, _ = Experiencia.objects.update_or_create(
                nombre=dato["nombre"],
                defaults={**dato, "publicada": True},
            )
            experiencia.categorias.set(categorias)

        cliente, creado = User.objects.get_or_create(username="cliente_demo")
        if creado:
            cliente.set_password("cliente123")
            cliente.save()

        self.stdout.write(self.style.SUCCESS("Datos demo cargados."))
        self.stdout.write("Cliente demo: cliente_demo / cliente123")
