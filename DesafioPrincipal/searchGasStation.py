import requests, math, sys, json, argparse

API_URL = "https://integracion.copec.cl/stations?codEs=-1&company=-1&region=-1&comuna=-1"
DEBUG = False

RADIUS_STEPS = [1, 5, 10, 25, 50, 100]

PRODUCT_EQ = {
    "93": ["gasolina93", "93"],
    "95": ["gasolina95", "95"],
    "97": ["gasolina97", "97"],
    "diesel": ["diesel"],
    "kerosene": ["kerosene", "kero"]
}
VALID_PRODUCTS = set(PRODUCT_EQ.keys())

def debug_print(msg):
    if DEBUG:
        print(f"[DEBUG] {msg}")

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    dist = R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    debug_print(f"Distancia calculada {round(dist,2)} km")
    return dist

def get_stations():
    try:
        r = requests.get(API_URL, timeout=25)
        r.raise_for_status()
        data = r.json()
        debug_print(f"Estaciones descargadas: {len(data)}")
        return data
    except Exception as e:
        print(json.dumps({"success": False, "error": f"Error al obtener datos: {e}"}))
        sys.exit(1)

def normalize_product(p):
    return p.lower().replace(" ", "")

def filter_by_product(stations, product):
    norm = normalize_product(product)
    forms = PRODUCT_EQ.get(norm, [])
    res = []
    for st in stations:
        for pr in st.get("Prices", []):
            prod_norm = pr.get("Producto", "").lower().replace(" ", "")
            if prod_norm in forms:
                try:
                    price_val = int(pr.get("Precio"))
                except (TypeError, ValueError):
                    continue
                res.append((st, price_val))
    debug_print(f"Filtradas por producto: {len(res)}")
    return res

def has_store(station):
    tienda = station.get("Tienda")
    return bool(tienda and tienda.get("CodigoTienda") not in [None, "", "null"])

def format_tienda(t):
    if not t or not t.get("CodigoTienda"):
        return None
    return {
        "codigo": t.get("CodigoTienda"),
        "nombre": t.get("NombreTienda"),
        "tipo": t.get("Tipo")
    }

def build_payload(st, price, dist):
    return {
        "id": st.get("CodEs"),
        "compania": st.get("Compania"),
        "direccion": st.get("Direccion"),
        "comuna": st.get("Comuna"),
        "region": st.get("Region"),
        "latitud": float(st.get("Latitud")),
        "longitud": float(st.get("Longitud")),
        "distancia_lineal": round(dist, 2),
        "precio_producto": price,
        "tienda": format_tienda(st.get("Tienda")),
        "tiene_tienda": has_store(st)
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

def search(lat, lng, product, store=False, cheapest=False, nearest=False):
    all_stations = get_stations()
    if normalize_product(product) not in VALID_PRODUCTS:
        return {"success": False, "error": f"Producto inválido. Opciones: {', '.join(sorted(VALID_PRODUCTS))}"}

    if nearest:
        filtered = filter_by_product(all_stations, product)
        if not filtered:
            return {"success": False, "data": None}
        enriched = _prepare_enriched(lat, lng, filtered)
        for radius in RADIUS_STEPS:
            candidates = [c for c in enriched if c[2] <= radius]
            if store:
                candidates = [c for c in candidates if c[3]]
            if not candidates:
                continue
            if cheapest:
                min_price = min(c[1] for c in candidates)
                price_group = [c for c in candidates if c[1] == min_price]
                best = min(price_group, key=lambda x: x[2])
            else:
                best = min(candidates, key=lambda x: x[2])
            st, price, dist, _ = best
            return {"success": True, "data": build_payload(st, price, dist)}
        return {"success": False, "data": None}
    else:
        # región/comuna mode
        region, comuna = _region_comuna_from_coords(all_stations, lat, lng)
        if not region or not comuna:
            return {"success": False, "data": None}
        filtered = filter_by_product(all_stations, product)
        if not filtered:
            return {"success": False, "data": None}
        enriched = _prepare_enriched(lat, lng, filtered)
        rc = [c for c in enriched if c[0].get("Region") == region and c[0].get("Comuna") == comuna]
        if not rc:
            return {"success": False, "data": None}
        if store:
            rc = [c for c in rc if c[3]]
            if not rc:
                return {"success": False, "data": None}
        if cheapest:
            min_price = min(c[1] for c in rc)
            price_group = [c for c in rc if c[1] == min_price]
            best = min(price_group, key=lambda x: x[2])
        else:
            best = min(rc, key=lambda x: x[2])  # desempate por distancia
        st, price, dist, _ = best
        return {"success": True, "data": build_payload(st, price, dist)}

def validate(lat, lng, product):
    errs = []
    try:
        float(lat); float(lng)
    except Exception:
        errs.append("Latitud y longitud deben ser números decimales válidos")
    if normalize_product(product) not in VALID_PRODUCTS:
        errs.append(f"Producto inválido. Opciones válidas: {', '.join(sorted(VALID_PRODUCTS))}")
    return errs

def main():
    parser = argparse.ArgumentParser(description="Buscador de estaciones")
    parser.add_argument("--lat", type=float, required=True)
    parser.add_argument("--lng", type=float, required=True)
    parser.add_argument("--product", type=str, required=True)
    parser.add_argument("--nearest", action="store_true",
                        help="Si se indica: búsqueda por distancia (radios). Si se omite: región/comuna derivadas.")
    parser.add_argument("--cheapest", action="store_true",
                        help="Menor precio (empate distancia).")
    parser.add_argument("--store", action="store_true",
                        help="Exige tienda.")
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()
    global DEBUG; DEBUG = args.debug
    errs = validate(args.lat, args.lng, args.product)
    if errs:
        print(json.dumps({"success": False, "error": "; ".join(errs)}, ensure_ascii=False))
        sys.exit(1)
    result = search(args.lat, args.lng, args.product,
                    store=args.store, cheapest=args.cheapest, nearest=args.nearest)
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()