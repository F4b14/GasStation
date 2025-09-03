from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.endpoints import router as api_router

app = FastAPI(
    title="Estaciones de Combustible API",
    description=(
        "API para búsqueda de estaciones de combustible basada en ubicación y filtros\n"
        "\nDocumentación interactiva: /docs (Swagger UI) y /redoc."
    ),
    version="0.1.0",
    contact={
        "name": "Soporte",
        "email": "fabiangonzalezfarias00@gmail.com"
    },
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", tags=["Info"])
def read_root():
    return {"message": "Bienvenido a la API de búsqueda de estaciones de combustible"}

app.include_router(api_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000)