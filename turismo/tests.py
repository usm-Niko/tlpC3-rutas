"""Pruebas de reservas, API pública y pronóstico."""
from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Categoria, Experiencia, Reserva
from .services import obtener_pronostico


class TurismoTests(TestCase):
    def setUp(self):
        self.categoria = Categoria.objects.create(nombre="Historia deportiva")
        self.experiencia = Experiencia.objects.create(
            nombre="Tour de prueba",
            descripcion="Experiencia para pruebas.",
            ubicacion="Santiago",
            latitud=Decimal("-33.45000"),
            longitud=Decimal("-70.66000"),
            fecha=timezone.localdate() + timedelta(days=3),
            duracion_minutos=90,
            precio_por_persona=Decimal("10000"),
            capacidad_maxima=5,
            publicada=True,
        )
        self.experiencia.categorias.add(self.categoria)
        self.oculta = Experiencia.objects.create(
            nombre="Experiencia no publicada",
            descripcion="Experiencia para pruebas.",
            ubicacion="Santiago",
            latitud=Decimal("-33.45000"),
            longitud=Decimal("-70.66000"),
            fecha=timezone.localdate() + timedelta(days=4),
            precio_por_persona=Decimal("8000"),
            capacidad_maxima=10,
        )
        self.usuario = User.objects.create_user(username="cliente", password="clave-prueba")

    def test_cancelar_reserva_libera_cupos(self):
        self.client.force_login(self.usuario)
        url = reverse("turismo:reservar", args=[self.experiencia.pk])
        respuesta = self.client.post(url, {"cantidad_participantes": 3})
        self.assertRedirects(respuesta, reverse("turismo:mis_reservas"))
        reserva = Reserva.objects.get(cliente=self.usuario)
        self.assertEqual(reserva.costo_total, Decimal("30000"))
        self.assertEqual(self.experiencia.cupos_disponibles, 2)

        cancelar = reverse("turismo:cancelar_reserva", args=[reserva.pk])
        self.assertRedirects(self.client.post(cancelar), reverse("turismo:mis_reservas"))
        self.assertEqual(self.experiencia.cupos_disponibles, 5)

    def test_no_permite_superar_cupos(self):
        Reserva.objects.create(
            cliente=self.usuario,
            experiencia=self.experiencia,
            cantidad_participantes=5,
        )
        otra_reserva = Reserva(
            cliente=self.usuario,
            experiencia=self.experiencia,
            cantidad_participantes=1,
            costo_total=Decimal("10000"),
        )
        with self.assertRaises(ValidationError):
            otra_reserva.full_clean()

    def test_api_solo_expone_publicadas_y_filtra_categoria(self):
        url = reverse("turismo:api_experiencias")
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta["Content-Type"], "application/json")
        self.assertEqual([item["id"] for item in respuesta.json()], [self.experiencia.pk])

        respuesta = self.client.get(url, {"categoria": self.categoria.pk})
        self.assertEqual(len(respuesta.json()), 1)
        otra = Categoria.objects.create(nombre="Otra categoría")
        for categoria in (otra.pk, "abc"):
            respuesta = self.client.get(url, {"categoria": categoria})
            self.assertEqual(respuesta.status_code, 200)
            self.assertEqual(respuesta.json(), [])

    def test_api_detalle_publico_y_errores(self):
        nombre_ruta = "turismo:api_experiencia_detalle"
        detalle = reverse(nombre_ruta, args=[self.experiencia.pk])
        respuesta = self.client.get(detalle)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["categorias"], [self.categoria.nombre])
        self.assertEqual(respuesta.json()["cupos_disponibles"], 5)

        for pk in (self.oculta.pk, self.oculta.pk + 1):
            self.assertEqual(self.client.get(reverse(nombre_ruta, args=[pk])).status_code, 404)

        for url in (reverse("turismo:api_experiencias"), detalle):
            for metodo in ("post", "put", "patch", "delete", "head", "options"):
                with self.subTest(url=url, metodo=metodo):
                    self.assertEqual(getattr(self.client, metodo)(url).status_code, 405)

    @patch("turismo.services.requests.get")
    def test_pronostico_muestra_datos_de_la_fecha_correcta(self, consulta):
        hoy = timezone.localdate()
        self.experiencia.fecha = hoy + timedelta(days=14)
        self.experiencia.save(update_fields=["fecha"])
        consulta.return_value.json.return_value = {
            "daily": {
                "time": [hoy.isoformat(), self.experiencia.fecha.isoformat()],
                "weather_code": [3, 0],
                "temperature_2m_min": [8, 12],
                "temperature_2m_max": [19, 23],
            }
        }

        detalle = reverse("turismo:detalle_experiencia", args=[self.experiencia.pk])
        self.assertContains(self.client.get(detalle), "Despejado")
        parametros = consulta.call_args.kwargs["params"]
        self.assertEqual(parametros["latitude"], self.experiencia.latitud)
        self.assertEqual(parametros["longitude"], self.experiencia.longitud)
        self.assertEqual(parametros["forecast_days"], 15)

    @patch("turismo.services.requests.get")
    def test_pronostico_no_consulta_fuera_del_plazo(self, consulta):
        for dias in (-1, 15):
            self.experiencia.fecha = timezone.localdate() + timedelta(days=dias)
            self.assertIsNone(obtener_pronostico(self.experiencia))
        consulta.assert_not_called()

    @patch("turismo.services.requests.get", side_effect=requests.Timeout)
    def test_el_detalle_funciona_si_open_meteo_falla(self, consulta):
        detalle = reverse("turismo:detalle_experiencia", args=[self.experiencia.pk])
        self.assertContains(self.client.get(detalle), "Pronóstico no disponible")
        consulta.assert_called_once()

    @patch("turismo.services.requests.get")
    def test_pronostico_incompleto_no_se_muestra(self, consulta):
        diario = {
            "time": [self.experiencia.fecha.isoformat()],
            "weather_code": [0],
            "temperature_2m_min": [],
            "temperature_2m_max": [23],
        }
        consulta.return_value.json.return_value = {"daily": diario}
        self.assertIsNone(obtener_pronostico(self.experiencia))
        diario["temperature_2m_min"] = [None]
        self.assertIsNone(obtener_pronostico(self.experiencia))
