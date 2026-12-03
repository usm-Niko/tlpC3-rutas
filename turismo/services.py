"""Consultas al servicio externo de pronóstico Open-Meteo."""
import requests
from django.utils import timezone


CODIGOS_CLIMA = {
    0: "Despejado",
    1: "Mayormente despejado",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Neblina",
    48: "Neblina con escarcha",
    51: "Llovizna ligera",
    53: "Llovizna moderada",
    55: "Llovizna intensa",
    56: "Llovizna helada ligera",
    57: "Llovizna helada intensa",
    61: "Lluvia ligera",
    63: "Lluvia moderada",
    65: "Lluvia intensa",
    66: "Lluvia helada ligera",
    67: "Lluvia helada intensa",
    71: "Nieve ligera",
    73: "Nieve moderada",
    75: "Nieve intensa",
    77: "Granos de nieve",
    80: "Chubascos ligeros",
    81: "Chubascos moderados",
    82: "Chubascos intensos",
    85: "Chubascos de nieve ligeros",
    86: "Chubascos de nieve intensos",
    95: "Tormenta",
    96: "Tormenta con granizo ligero",
    99: "Tormenta con granizo intenso",
}


def obtener_pronostico(experiencia):
    """Busca el tiempo para la fecha del tour. Devuelve None si faltan datos."""
    dias = (experiencia.fecha - timezone.localdate()).days
    if not 0 <= dias <= 14:
        return None

    parametros = {
        "latitude": experiencia.latitud,
        "longitude": experiencia.longitud,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min",
        "timezone": "America/Santiago",
        # El día de hoy cuenta como el primero de los 15 días solicitados.
        "forecast_days": 15,
    }

    try:
        respuesta = requests.get("https://api.open-meteo.com/v1/forecast", params=parametros, timeout=5)
        respuesta.raise_for_status()
        diario = respuesta.json()["daily"]
        fechas = diario["time"]
        if not isinstance(fechas, list):
            return None
        indice = fechas.index(experiencia.fecha.isoformat())
        codigo = diario["weather_code"][indice]
        minima = diario["temperature_2m_min"][indice]
        maxima = diario["temperature_2m_max"][indice]
        if None in (codigo, minima, maxima):
            return None

        return {
            "condicion": CODIGOS_CLIMA.get(codigo, "Condición no disponible"),
            "minima": minima,
            "maxima": maxima,
        }
    except (requests.RequestException, KeyError, IndexError, ValueError, TypeError):
        return None
