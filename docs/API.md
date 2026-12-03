# API REST

URL local: `http://127.0.0.1:8000`. Las respuestas son JSON y puedes abrir las rutas en el navegador sin iniciar sesión.

| Método | Ruta | Resultado |
| --- | --- | --- |
| `GET` | `/api/experiencias/` | Lista de experiencias publicadas. |
| `GET` | `/api/experiencias/?categoria=1` | Lista filtrada por el ID de una categoría. Si el ID es inválido o no hay coincidencias, devuelve `[]`. |
| `GET` | `/api/experiencias/1/` | Detalle de una experiencia publicada. |

El parámetro `categoria` es opcional y espera un entero. Sustituye `1` por el ID que quieras consultar.

## Ejemplo de detalle

```json
{
  "id": 1,
  "nombre": "Tour Estadio Nacional",
  "descripcion": "Recorrido guiado por las tribunas.",
  "ubicacion": "Ñuñoa, Santiago",
  "latitud": "-33.46408",
  "longitud": "-70.61001",
  "imagen": "http://127.0.0.1:8000/static/turismo/img/nacional.jpg",
  "fecha": "2026-12-05",
  "duracion_minutos": 90,
  "precio_por_persona": "12000.00",
  "capacidad_maxima": 25,
  "cupos_disponibles": 25,
  "categorias": ["Historia deportiva"]
}
```

- `200 OK`: consulta exitosa.
- `404 Not Found`: el ID de la experiencia no existe o la experiencia no está publicada.
- `405 Method Not Allowed`: cualquier método distinto de `GET`, incluidos `POST`, `PUT`, `PATCH`, `DELETE`, `HEAD` y `OPTIONS`.

La API pública no entrega datos de usuarios ni de reservas individuales.
