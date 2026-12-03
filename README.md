# Rutas Deportivas Chile

Nicolás Espinoza

## Ejecutar en Windows

Abre en VS Code la carpeta que contiene `manage.py`. Usa Python 3.10 o superior (probado con Python 3.13).

Si todavía no tienes el entorno virtual, créalo:

```cmd
python -m venv .venv
```

Ejecuta estos comandos uno por uno. Funcionan en CMD y PowerShell sin activar el entorno:

```cmd
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py cargar_datos_demo
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

Crea el superusuario una sola vez si vas a usar el panel de administración. Para volver a abrir el sitio después, basta con el último comando.

- [Sitio](http://127.0.0.1:8000/)
- [Administración](http://127.0.0.1:8000/admin/)
- Cliente de demostración: `cliente_demo` / `cliente123`.

`cargar_datos_demo` agrega tres experiencias con fotos incluidas en el proyecto. Si ya tenías la versión anterior, ejecuta primero `migrate` y vuelve a cargar los datos demo. Las fotos que hayas configurado por URL conservan prioridad. [Créditos de las fotografías](docs/IMAGENES.md).

## API y pronóstico

- [Lista de experiencias publicadas](http://127.0.0.1:8000/api/experiencias/)
- [Filtro por categoría](http://127.0.0.1:8000/api/experiencias/?categoria=1)
- [Detalle por ID](http://127.0.0.1:8000/api/experiencias/1/)

La API propia es pública, responde JSON y admite solo `GET`. Los IDs de los ejemplos pueden variar según los datos cargados. Consulta [docs/API.md](docs/API.md) para ver el formato de la respuesta y los códigos de estado.

El sitio consulta [Open-Meteo](https://open-meteo.com/en/docs) para mostrar el pronóstico de las experiencias de hoy a 14 días. Si el servicio no responde, el sitio sigue funcionando sin el pronóstico.

## Pruebas

```cmd
.\.venv\Scripts\python.exe manage.py test
```

## Si falla un comando

| Problema | Solución |
| --- | --- |
| Windows no reconoce `python` | Prueba con `py -m venv .venv`. Si tampoco funciona, instala Python y vuelve a abrir VS Code. |
| No encuentra `manage.py` o `requirements.txt` | Abre en VS Code la carpeta raíz del proyecto y luego una terminal nueva. |
| Falta Django, `rest_framework` o `requests` | Repite el comando de instalación de `requirements.txt` con el Python del entorno. |
| Aparece `no such table` | Ejecuta `manage.py migrate` con el Python del entorno. |
| El puerto 8000 está ocupado | Ejecuta `.\.venv\Scripts\python.exe manage.py runserver 8001` y abre [el sitio en el puerto 8001](http://127.0.0.1:8001/). |
