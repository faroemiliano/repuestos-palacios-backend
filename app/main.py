from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.routers.categoria_router import router as categoria_router
from app.api.routers.categoria_marca_router import (
    router as categoria_marca_router,
)
from app.api.routers.marca_router import router as marca_router
from app.api.routers.producto_router import router as producto_router
from app.api.routers.imagen_producto_router import router as imagen_producto_router
from app.api.routers.especificacion_producto_router import (
    router as especificacion_producto_router,
)
from app.api.routers.consulta_router import router as consulta_router
from app.api.routers.admin_auth_router import router as admin_auth_router
from app.api.routers.cliente_auth_router import router as cliente_auth_router
from app.api.routers.admin_clientes_router import router as admin_clientes_router
from app.api.routers.admin_precios_router import router as admin_precios_router
from fastapi.staticfiles import StaticFiles

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
)

app.mount(
    "/uploads",
    StaticFiles(directory="uploads"),
    name="uploads",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip().rstrip("/")
        for origin in settings.CORS_ORIGINS.split(",")
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(categoria_router)
app.include_router(categoria_marca_router)
app.include_router(marca_router)
app.include_router(admin_precios_router)
app.include_router(producto_router)
app.include_router(imagen_producto_router)
app.include_router(especificacion_producto_router)
app.include_router(consulta_router)
app.include_router(admin_auth_router)
app.include_router(cliente_auth_router)
app.include_router(admin_clientes_router)

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "message": "Repuestos API funcionando",
    }
