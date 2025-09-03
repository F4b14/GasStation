from pydantic import BaseModel, Field
from typing import Optional, Any, Dict, List

class Station(BaseModel):
    id: str = Field(example="70266", description="Código de la estación (CodEs).")
    compania: str = Field(example="SHELL")
    direccion: str = Field(example="10 De Julio Huamachuco 1254")
    comuna: str = Field(example="Santiago")
    region: str = Field(example="METROPOLITANA")
    latitud: float = Field(example=-33.454518021)
    longitud: float = Field(example=-70.652175018)
    producto: str = Field(example="95", description="Producto solicitado normalizado (93|95|97|diesel|kerosene).")
    distancia_lineal: float = Field(example=0.12, description="Distancia en km (haversine) redondeada a 2 decimales.")
    precio_producto: int = Field(example=1259, description="Precio entero del producto solicitado.")
    tienda: Optional[Dict[str, Any]] = Field(
        default=None,
        example={"codigo": "2510", "nombre": "Pronto Antofagasta", "tipo": "Pronto"},
        description="Datos de la tienda si existe; null si no hay."
    )
    tiene_tienda: bool = Field(example=False, description="True si la estación tiene tienda asociada.")

class StationResponse(BaseModel):
    success: bool = Field(example=True)
    data: Station

class SearchParams(BaseModel):
    lat: float = Field(
        default=-33.4556298851134556298851134,
        example=-33.4556298851134556298851134,
        description="Latitud (default de ejemplo para prueba rápida)."
    )
    lng: float = Field(
        default=-70.65127431345601,
        example=-70.65127431345601,
        description="Longitud (default de ejemplo para prueba rápida)."
    )
    product: str = Field(
        default="95",
        example="95",
        description="Producto (default 95) opciones: 93|95|97|diesel|kerosene."
    )
    nearest: Optional[bool] = Field(
        default=False,
        description="True: radios progresivos. False: región/comuna."
    )
    store: Optional[bool] = Field(default=False, description="Filtrar estaciones con tienda.")
    cheapest: Optional[bool] = Field(default=False, description="Seleccionar menor precio (empate distancia).")

class StationBasic(BaseModel):
    id: str
    compania: str
    direccion: str
    comuna: str
    region: str
    latitud: float
    longitud: float
    tiene_tienda: bool
    productos: Dict[str, int] = Field(
        description="Mapa producto_normalizado -> precio entero."
    )

class StationListResponse(BaseModel):
    success: bool = True
    count: int
    data: List[StationBasic]

class ProductsResponse(BaseModel):
    success: bool = True
    products: List[str]

class BrandsResponse(BaseModel):
    success: bool = True
    brands: List[str]

class HealthResponse(BaseModel):
    status: str = "ok"
    version: str = Field(example="0.1.0")