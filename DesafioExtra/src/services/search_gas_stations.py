import math
import requests
from fastapi import HTTPException
from src.core.config import settings

API_URL = settings.api_url

EQUIVALENCIAS = {
    "93": ["gasolina93", "93"],
    "95": ["gasolina95", "95"],
    "97": ["gasolina97", "97"],
    "diesel": ["diesel"],
    "kerosene": ["kerosene", "kero"]
}

RADIUS_STEPS = [1, 2, 5, 10, 25, 50, 100]
VALID_PRODUCTS = set(EQUIVALENCIAS.keys())

def normalize_product(product: str) -> str:
    return product.lower().replace(" ", "")

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

def fetch_stations():
    try:
        r = requests.get(API_URL, timeout=25)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=f"Error consultando API externa: {e}")

def filter_stations_by_product(stations, product):
    norm = normalize_product(product)
    valid_forms = EQUIVALENCIAS.get(norm, [])
    filtered = []
    for st in stations:
        for p in st.get("Prices", []):
            prod_norm = p.get("Producto", "").lower().replace(" ", "")
            if prod_norm in valid_forms:
                try:
                    precio_int = int(p.get("Precio"))
                except (TypeError, ValueError):
                    continue
                filtered.append((st, precio_int))
    return filtered

def has_store(station):
    tienda = station.get("Tienda")
    return bool(tienda and tienda.get("CodigoTienda") not in [None, "", "null"])

def format_tienda(raw):
    if not raw or not raw.get("CodigoTienda"):
        return None
    return {
        "codigo": raw.get("CodigoTienda"),
        "nombre": raw.get("NombreTienda"),
        "tipo": raw.get("Tipo")
    }

def build_response(station, price, dist, product_norm):
    return {
        "id": station.get("CodEs"),
        "compania": station.get("Compania"),
        "direccion": station.get("Direccion"),
        "comuna": station.get("Comuna"),
        "region": station.get("Region"),
        "latitud": float(station.get("Latitud")),
        "longitud": float(station.get("Longitud")),
        "producto": product_norm,
        "distancia_lineal": round(dist, 2),
        "precio_producto": price,
        "tienda": format_tienda(station.get("Tienda")),
        "tiene_tienda": has_store(station)
    }

def _prepare_enriched(lat, lng, filtered):
    enriched = []
    for st, price in filtered:
        try:
            d = haversine(lat, lng, float(st["Latitud"]), float(st["Longitud"]))
        except (ValueError, TypeError):
            continue
        enriched.append((st, price, d, has_store(st)))
    return enriched

def _region_comuna_from_coords(all_stations, lat, lng):
    # Usa estación más cercana (sin filtrar por producto) para inferir región/comuna
    closest = None
    best_d = 1e12
    for st in all_stations:
        try:
            d = haversine(lat, lng, float(st["Latitud"]), float(st["Longitud"]))
        except (ValueError, TypeError):
            continue
        if d < best_d:
            best_d = d
            closest = st
    if not closest:
        return None, None
    return closest.get("Region"), closest.get("Comuna")

def search_mode_distance(enriched, store, cheapest, product_norm):
    # Radios progresivos
    for radius in RADIUS_STEPS:
        candidates = [c for c in enriched if c[2] <= radius]
        if store:
            candidates = [c for c in candidates if c[3]]
        if not candidates:
            continue
        if cheapest:
            min_price = min(c[1] for c in candidates)
            price_group = [c for c in candidates if c[1] == min_price]
            chosen = min(price_group, key=lambda x: x[2])
        else:
            chosen = min(candidates, key=lambda x: x[2])
        st, price, dist, _ = chosen
        return build_response(st, price, dist, product_norm)
    return None

def search_mode_region_comuna(lat, lng, all_stations, product, store, cheapest, product_norm):
    region, comuna = _region_comuna_from_coords(all_stations, lat, lng)
    if not region or not comuna:
        return {"success": False, "error": "No se pudo determinar región/comuna desde las coordenadas."}
    product_filtered = filter_stations_by_product(all_stations, product)
    if not product_filtered:
        return {"success": False, "error": "Producto sin coincidencias."}
    enriched = _prepare_enriched(lat, lng, product_filtered)
    rc_candidates = [c for c in enriched if c[0].get("Region") == region and c[0].get("Comuna") == comuna]
    if not rc_candidates:
        return {"success": False, "error": "Sin estaciones del producto en la misma región/comuna."}
    if store:
        rc_candidates = [c for c in rc_candidates if c[3]]
        if not rc_candidates:
            return {"success": False, "error": "Sin estaciones con tienda en región/comuna."}
    if cheapest:
        min_price = min(c[1] for c in rc_candidates)
        price_group = [c for c in rc_candidates if c[1] == min_price]
        chosen = min(price_group, key=lambda x: x[2])
    else:
        chosen = min(rc_candidates, key=lambda x: x[2])
    st, price, dist, _ = chosen
    return {"success": True, "data": build_response(st, price, dist, product_norm)}

def expand_search(lat, lng, product, store=False, cheapest=False, nearest=True):
    all_stations = fetch_stations()
    product_norm = normalize_product(product)
    if product_norm not in VALID_PRODUCTS:
        return {"success": False, "error": f"Producto inválido. Opciones válidas: {', '.join(sorted(VALID_PRODUCTS))}"}

    if nearest:
        filtered = filter_stations_by_product(all_stations, product)
        if not filtered:
            return {"success": False, "error": "No se encontraron estaciones para ese producto."}
        enriched = _prepare_enriched(lat, lng, filtered)
        resp = search_mode_distance(enriched, store, cheapest, product_norm)
        if not resp:
            return {"success": False, "error": "No se encontraron estaciones dentro de 100 km con los criterios."}
        return {"success": True, "data": resp}
    else:
        return search_mode_region_comuna(lat, lng, all_stations, product, store, cheapest, product_norm)

def search_stations(lat: float, lng: float, product: str, nearest: bool = True, store: bool = False, cheapest: bool = False):
    return expand_search(lat, lng, product, store=store, cheapest=cheapest, nearest=nearest)