# KIU_SYS - Sistema de Gestión de Viajes

Sistema Flask para la gestión de viajes y búsqueda de trayectos.

## Instalación

### Instalación Local

1. Crear un entorno virtual (recomendado):
```bash
python -m venv venv
```

2. Activar el entorno virtual:
- Windows:
```bash
venv\Scripts\activate
```
- Linux/Mac:
```bash
source venv/bin/activate
```

3. Instalar dependencias:
```bash
pip install -r requirements.txt
```

4. Ejecutar la aplicación:
```bash
cd app
python app.py
```

La aplicación estará disponible en `http://localhost:5006`

### Instalación con Docker

1. Construir la imagen Docker:
```bash
docker build -t kiu-sys .
```

2. Ejecutar el contenedor:
```bash
docker run -p 5006:5006 kiu-sys
```

La aplicación estará disponible en `http://localhost:5006`

#### Variables de Entorno del Contenedor

El Dockerfile incluye las siguientes variables de entorno:
- `FLASK_APP=app.py`: Aplicación Flask principal
- `TYPE_ENV=MOCK`: Modo de ejecución (MOCK para datos de prueba, otro valor para usar API real)
- `API_URL_FLIGHTS=https://gitlab.com/flight-events`: URL del endpoint de la API de vuelos

Para modificar estas variables, edita el Dockerfile o usa el flag `-e` al ejecutar el contenedor:
```bash
docker run -p 5006:5006 -e TYPE_ENV=PROD -e API_URL_FLIGHTS=https://api.example.com/flights kiu-sys
```

**Nota:** Si `TYPE_ENV=MOCK`, el sistema usará datos de prueba hardcodeados. Para cualquier otro valor, consumirá la API externa especificada en `API_URL_FLIGHTS`.

## Autenticación

La API utiliza **HTTP Basic Authentication**. Las credenciales disponibles son:

- Usuario: `app` / Contraseña: `Energia2025`
- Usuario: `admin` / Contraseña: `Juncal291`

**Nota:** En producción, estas credenciales deberían almacenarse en una base de datos segura en lugar de estar hardcodeadas.

## Endpoints

### GET /journeys/search

Busca viajes según los parámetros proporcionados. Requiere autenticación HTTP Basic.

**Parámetros de consulta:**
- `date` (requerido): Fecha del viaje (formato: YYYY-MM-DD)
- `from` (requerido): Origen del viaje
- `to` (requerido): Destino del viaje

**Ejemplo de uso con cURL:**
```bash
curl -u app:Energia2025 "http://localhost:5006/journeys/search?date=2024-01-15&from=Madrid&to=Barcelona"
```

**Ejemplo de uso con Postman/HTTP Client:**
```
GET http://localhost:5006/journeys/search?date=2024-01-15&from=Madrid&to=Barcelona
Authorization: Basic YXBwOkVuZXJnaWEyMDI1
```

**Respuesta exitosa (200):**
```json
[
    {
        "connections": 2,
        "path": [
            {
                "flight_number": "XX1234",
                "from": "Madrid",
                "to": "Barcelona",
                "departure_time": "2024-01-15 00:00",
                "arrival_time": "2024-01-15 00:00"
            }
        ]
    }
]
```

**Respuesta de error (400):**
```json
{
    "error": "falta el argumento date"
}
```

**Respuesta de error de autenticación (401):**
```json
{
    "message": "Authentication required"
}
```

## Estructura del Proyecto

```
KIU_SYS/
├── app/
│   ├── app.py                 # Aplicación principal Flask
│   ├── flights.py             # Lógica de vuelos y búsqueda de trayectos
│   ├── validations.py         # Funciones de validación
│   └── constants.py           # Constantes y variables de entorno
├── Dockerfile                 # Configuración Docker
├── requirements.txt           # Dependencias del proyecto
└── README.md                  # Este archivo
```

## Funcionalidades

### Obtención de Vuelos

El sistema puede obtener vuelos de dos formas:

1. **Modo MOCK** (`TYPE_ENV=MOCK`): Utiliza datos de prueba hardcodeados para desarrollo y testing.

2. **Modo API** (cualquier otro valor de `TYPE_ENV`): Consume una API externa mediante la función `get_api_flights()` que:
   - Realiza una petición GET al endpoint especificado en `API_URL_FLIGHTS`
   - Envía el header `accept: application/json`
   - Retorna los datos en formato Python (lista de diccionarios)

**Estructura esperada de la API:**
```json
[
  {
    "flight_number": "IB1234",
    "departure_city": "MAD",
    "arrival_city": "BUE",
    "departure_datetime": "2021-12-31T23:59:59.000Z",
    "arrival_datetime": "2022-01-01T00:00:00.000Z"
  }
]
```

### Búsqueda de Trayectos

La función `get_events()` busca trayectos que cumplan con los criterios especificados:

- **Vuelos directos**: Vuelos que coinciden exactamente con la fecha, origen y destino solicitados.
- **Vuelos con conexión**: Combina dos vuelos donde:
  - El destino del primer vuelo coincide con el origen del segundo vuelo
  - El destino final del segundo vuelo coincide con el destino solicitado
  - La diferencia entre la llegada del primer vuelo y la salida del segundo no excede 4 horas (`MAXIMO_HS_NEXO`)
  - La duración total del viaje (desde la salida del primer vuelo hasta la llegada del segundo) no excede 24 horas (`MAXIMO_HS_VIAJE`)

### Constantes

El sistema utiliza las siguientes constantes definidas en `constants.py`:
- `MAXIMO_HS_NEXO = 4`: Máximo de horas permitidas entre conexiones de vuelos
- `MAXIMO_HS_VIAJE = 24`: Máximo de horas permitidas para la duración total del viaje

## Tecnologías Utilizadas

- **Flask 3.0.0**: Framework web de Python
- **Flask-CORS 5.0.0**: Soporte para Cross-Origin Resource Sharing
- **Flask-HTTPAuth 5.0.0**: Autenticación HTTP Basic
- **Werkzeug 3.0.1**: Utilidades WSGI
- **requests 2.31.0**: Librería para realizar peticiones HTTP a APIs externas
- **python-dotenv 1.2.1**: Carga de variables de entorno desde archivo .env
- **Python 3.13**: Versión de Python utilizada en Docker

## Configuración de Variables de Entorno

Para ejecutar la aplicación localmente, crea un archivo `.env` en la raíz del proyecto con las siguientes variables:

```env
TYPE_ENV=MOCK
API_URL_FLIGHTS=https://gitlab.com/flight-events
```

- `TYPE_ENV`: Define el modo de ejecución. Use `MOCK` para datos de prueba o cualquier otro valor para consumir la API real.
- `API_URL_FLIGHTS`: URL del endpoint de la API de vuelos (solo se usa cuando `TYPE_ENV` no es `MOCK`).

