# Buscador de Estaciones de Combustible

## Instalación

1. Clona el repositorio y entra a la carpeta del proyecto.
2. Instala las dependencias:

```bash
pip install -r requirements.txt
```

## Uso

### Parámetros

- `lat`: Latitud (requerido, número decimal)
- `lng`: Longitud (requerido, número decimal)
- `product`: Tipo de combustible (**"93"**, **"95"**, **"97"**, **"diesel"**, **"kerosene"**, requerido)
- `nearest`: (opcional) Si se incluye, fuerza la búsqueda por la estación más cercana (por defecto ya se busca la más cercana si no se especifica otro criterio)
- `store`: Con tienda (opcional)
- `cheapest`: Con menor precio (opcional)
- `debug`: Activa el modo debug (opcional, muestra información detallada en consola)

**Importante:**  
La estación encontrada debe estar a **1.0 km o menos** de las coordenadas indicadas.  
Si no existe ninguna estación dentro de ese rango, la búsqueda se amplía progresivamente hasta 100 km.

Ejecuta el script con los parámetros requeridos:

```bash
python searchGasStation.py --lat <LATITUD> --lng <LONGITUD> --product <PRODUCTO>
```

Si deseas activar búsquedas específicas agrega flags:

- `--nearest` para indicar explícitamente la búsqueda de la más cercana (opcional si este es el comportamiento por defecto).
- `--cheapest` para priorizar menor precio (combinable).
- `--store` para requerir tienda.
- `--debug` para ver información detallada en consola.

Ejemplo:

```bash
python searchGasStation.py --lat -33.4556298851134556298851134 --lng -70.65127431345601 --product 93 --cheapest --store --debug
```

Ejemplo incluyendo --nearest explícito:

```bash
python searchGasStation.py --lat -33.4556298851134556298851134 --lng -70.65127431345601 --product 93 --nearest
```

## Respuesta

La respuesta será un JSON con la información relevante de la estación encontrada.

```json
{
  "success": true,
  "data": {
    "id": "60540",
    "compania": "COPEC",
    "direccion": "Lord Cochrane Nº 152",
    "comuna": "Santiago",
    "region": "METROPOLITANA",
    "latitud": -33.4478090836,
    "longitud": -70.65127431345601,
    "distancia_lineal": 0.05,
    "precio_producto": 1240,
    "tienda": {
      "codigo": "2510",
      "nombre": "Pronto Santiago",
      "tipo": "Pronto"
    },
    "tiene_tienda": true
  }
}
```

Si no se encuentra estación, la respuesta será:

```json
{
  "success": false,
  "data": null
}
```

Si hay error de parámetros:

```json
{
  "success": false,
  "error": "Latitud y longitud deben ser números decimales válidos; Producto inválido. Opciones válidas: 93, 95, 97, diesel, kerosene"
}
```

## Manejo de errores

- El script valida los parámetros y muestra mensajes informativos en caso de error.
- Si no se encuentra estación, la respuesta será `success: false` y `data: null`.
- Si los parámetros son inválidos, se muestra un mensaje en el campo `error`.

## Contacto

Una vez listo, sube el código a GitHub y envía un correo a apinochet@gestionelalto.cl informando que el código está listo.