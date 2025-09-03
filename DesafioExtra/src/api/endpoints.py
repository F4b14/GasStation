from fastapi import APIRouter, HTTPException, Depends, Query
from src.models.schemas import (
    StationResponse,
    SearchParams,
    StationListResponse,
    StationBasic,
    ProductsResponse,
    HealthResponse,
    BrandsResponse
)
from src.services.search_gas_stations import (
    search_stations,
    fetch_stations,
    filter_stations_by_product,
    normalize_product,
    EQUIVALENCIAS,
    has_store
)

router = APIRouter()

@router.get(
    "/api/stations/search",
    response_model=StationResponse,
    tags=["Búsqueda"],
    summary="Buscar estación según filtros",
    description=(
        "Modos:\n"
        "- nearest=True: radios progresivos (1,2,5,10,25,50,100 km) distancia primero.\n"
        "- nearest=False: usa región y comuna (derivadas de coordenadas) para limitar búsqueda.\n"
        "Filtros:\n"
        "- store: exige tienda.\n"
        "- cheapest: menor precio (empate distancia).\n"
        "Combinables."
    )
)
async def search_gas_stations(params: SearchParams = Depends()):
    result = search_stations(
        lat=params.lat ,
        lng=params.lng,
        product=params.product,
        nearest=params.nearest ,
        store=params.store,
        cheapest=params.cheapest
    )
    if not result['success']:
        raise HTTPException(status_code=404, detail=result['error'])
    return {"success": True, "data": result['data']}

def _station_basic_struct(raw: dict) -> StationBasic:
    productos = {}
    for p in raw.get("Prices", []):
        prod_norm = p.get("Producto", "").lower().replace(" ", "")
        try:
            precio_int = int(p.get("Precio"))
        except (TypeError, ValueError):
            continue
        productos[prod_norm] = precio_int
    return StationBasic(
        id=raw.get("CodEs"),
        compania=raw.get("Compania"),
        direccion=raw.get("Direccion"),
        comuna=raw.get("Comuna"),
        region=raw.get("Region"),
        latitud=float(raw.get("Latitud")),
        longitud=float(raw.get("Longitud")),
        tiene_tienda=has_store(raw),
        productos=productos
    )

@router.get(
    "/api/stations",
    response_model=StationListResponse,
    tags=["Estaciones"],
    summary="Listar estaciones"
)
def list_stations(
    region: str | None = Query(default=None, description="Nombre exacto de la región"),
    comuna: str | None = Query(default=None, description="Nombre exacto de la comuna"),
    product: str | None = Query(default=None, description="Filtrar estaciones que tengan este producto"),
    store: bool = Query(default=False, description="Solo con tienda")
):
    stations = fetch_stations()
    if region:
        stations = [s for s in stations if s.get("Region", "").lower() == region.lower()]
    if comuna:
        stations = [s for s in stations if s.get("Comuna", "").lower() == comuna.lower()]
    if store:
        stations = [s for s in stations if has_store(s)]
    if product:
        norm = normalize_product(product)
        valid = []
        eq = {norm: EQUIVALENCIAS.get(norm, [])}
        for st in stations:
            for p in st.get("Prices", []):
                prod_norm = p.get("Producto", "").lower().replace(" ", "")
                if prod_norm in eq.get(norm, []):
                    valid.append(st)
                    break
        stations = valid
    data = [_station_basic_struct(s) for s in stations]
    return {"success": True, "count": len(data), "data": data}

@router.get(
    "/api/stations/{station_id}",
    response_model=StationBasic,
    tags=["Estaciones"],
    summary="Obtener detalle básico de una estación"
)
def get_station(station_id: str):
    stations = fetch_stations()
    for s in stations:
        if s.get("CodEs") == station_id:
            return _station_basic_struct(s)
    raise HTTPException(status_code=404, detail="Estación no encontrada")

@router.get(
    "/api/products",
    response_model=ProductsResponse,
    tags=["Estaciones"],
    summary="Lista de productos soportados"
)
def get_products():
    return {"success": True, "products": sorted(EQUIVALENCIAS.keys())}

@router.get(
    "/api/brands",
    response_model=BrandsResponse,
    tags=["Estaciones"],
    summary="Lista de marcas (compañías) disponibles"
)
def get_brands():
    stations = fetch_stations()
    brands = sorted({s.get("Compania") for s in stations if s.get("Compania")})
    return {"success": True, "brands": brands}

@router.get(
    "/health",
    response_model=HealthResponse,
    tags=["Info"],
    summary="Estado de la API"
)
def health():
    return {"status": "ok", "version": "0.1.0"}