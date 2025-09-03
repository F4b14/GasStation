# Estaciones de Combustible API

## Objetivo
Este proyecto consiste en una API REST desarrollada con FastAPI que permite buscar estaciones de combustible basándose en ubicación geográfica y diferentes criterios de búsqueda, utilizando la API de [Bencina en Línea](https://www.bencinaenlinea.cl/#/busqueda_estaciones).

## Estructura del Proyecto
El proyecto está organizado de la siguiente manera:

```
DesafiExtra
├── src
│   ├── main.py                # Punto de entrada de la aplicación
│   ├── api
│   │   ├── endpoints.py        # Definición de los endpoints de la API REST
│   │   └── __init__.py
│   ├── services
│   │   └── search_gas_stations.py # Lógica para buscar estaciones de combustible
│   ├── models
│   │   ├── schemas.py          # Definición de los modelos Pydantic
│   │   └── __init__.py
│   ├── core
│   │   ├── config.py           # Configuración de la aplicación
│   │   └── __init__.py
│   └── utils
│       ├── distance.py         # Funciones utilitarias para calcular distancias
│       └── __init__.py
├── tests
│   ├── __init__.py
│   └── test_search.py          # Pruebas unitarias para la funcionalidad de búsqueda
├── requirements.txt            # Dependencias del proyecto
└── README.md                   # Documentación del proyecto
```

## Instalación
Para instalar las dependencias necesarias, asegúrate de tener `pip` instalado y ejecuta el siguiente comando en la raíz del proyecto:

```
pip install -r requirements.txt
```

## Ejecución
Para ejecutar la API REST, utiliza el siguiente comando:

```
python -m uvicorn src.main:app --reload
```

Esto iniciará el servidor en `http://127.0.0.1:8000`.


## Endpoints Disponibles

### 1. Búsqueda de Estaciones
```
GET /api/stations/search?lat={latitud}&lng={longitud}&product={producto}&nearest={bool}&store={bool}&cheapest={bool}
```
Busca la estación más relevante según los filtros.

### 2. Listar Estaciones
```
GET /api/stations?region={region}&comuna={comuna}&product={producto}&store={bool}
```
Devuelve una lista de estaciones filtradas por región, comuna, producto y si tienen tienda.

### 3. Detalle de Estación
```
GET /api/stations/{station_id}
```
Devuelve el detalle básico de una estación específica por su ID.

### 4. Lista de Productos
```
GET /api/products
```
Devuelve la lista de productos soportados por la API.

### 5. Lista de Marcas
```
GET /api/brands
```
Devuelve la lista de compañías/marcas disponibles.

### 6. Estado de la API
```
GET /health
```
Devuelve el estado y versión de la API.

## Uso de la API
La API REST permite realizar búsquedas de estaciones de combustible a través de los siguientes endpoints:

### Búsqueda de Estaciones
```
GET /api/stations/search?lat={latitud}&lng={longitud}&product={producto}&nearest={bool}&store={bool}&cheapest={bool}
```

#### Parámetros
- `lat`: Latitud (número decimal, requerido)
- `lng`: Longitud (número decimal, requerido)
- `product`: Tipo de combustible ("93", "95", "97", "diesel", "kerosene", requerido)
- `nearest`: Buscar la más cercana (opcional)
- `store`: Con tienda (opcional)
- `cheapest`: Con menor precio (opcional)

#### Respuesta
La respuesta será un objeto JSON que contiene información sobre la estación de combustible más relevante según los criterios de búsqueda.

### Ejemplos de Búsqueda

Ejemplo 1: Estación más cercana con gasolina 95
```
curl "http://127.0.0.1:8000/api/stations/search?lat=-33.4556298851134556298851134&lng=-70.65127431345601&product=95&nearest=true"
```
Respuesta (ejemplo):
```json
{
  "success": true,
  "data": {
    "id": "70266",
    "compania": "SHELL",
    "direccion": "10 De Julio Huamachuco 1254",
    "comuna": "Santiago",
    "region": "METROPOLITANA",
    "latitud": -33.454518021,
    "longitud": -70.652175018,
    "precio_producto": 1259,
    "tienda": {
      "CodigoTienda": null,
      "NombreTienda": null,
      "Tipo": null
    },
    "tiene_tienda": false
  }
}
```

Ejemplo 2: Estación más cercana con menor precio por producto
```
curl "http://127.0.0.1:8000/api/stations/search?lat=-33.45556298851134&lng=-70.65127431345601&product=diesel&cheapest=true"
```

Ejemplo 3: Estación más cercana con tienda por producto 
```
curl "http://127.0.0.1:8000/api/stations/search?lat=-33.44&lng=-70.65&product=93&nearest=true&store=true"
```



Ejemplo 4: Estación más cercana con tienda y menor precio por producto
Nota: La lógica interna definirá la prioridad (aclarar en documentación si es primero cheapest luego nearest, etc.).
```
curl "http://127.0.0.1:8000/api/stations/search?lat=-33.45556298851134&lng=-70.67&product=95&nearest=true&cheapest=true&store=true"
```

Ejemplo 5: Uso desde Python con requests
```python
import requests

params = {
    "lat": -33.45556298851134,
    "lng": -70.65127431345601,
    "product": "97",
    "cheapest": "true"
}

r = requests.get("http://127.0.0.1:8000/api/stations/search", params=params)
print(r.json())
```
Notas:
- Si se pasan múltiples banderas (nearest y cheapest) documentar el orden de resolución (ej. primero filtra por tienda, luego ordena por precio y finalmente por distancia).
- Los valores booleanos pueden enviarse como true / false (insensible a mayúsculas si se normaliza).

## Manejo de Errores
La API maneja errores y excepciones adecuadamente, proporcionando respuestas informativas en caso de que los parámetros de entrada sean inválidos o si no se encuentran estaciones que cumplan con los criterios especificados.

## Documentación Swagger / OpenAPI

Al levantar el servidor:
- Swagger UI: http://127.0.0.1:8000/docs
- Redoc: http://127.0.0.1:8000/redoc
- OpenAPI JSON: http://127.0.0.1:8000/openapi.json

Incluye ejemplos de parámetros y del modelo de respuesta (Station).

## Contribuciones
Si deseas contribuir a este proyecto, siéntete libre de hacer un fork del repositorio y enviar un pull request con tus mejoras.

## Contacto
Para cualquier consulta o comentario, puedes contactar a [fabiangonzalezfarias00@gmail.com].