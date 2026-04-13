"""
main.py — Entry point de la API FastAPI.

Para levantar el servidor:
    python run_dev.py          ← script con apertura automática del navegador
    python main.py             ← uvicorn directo
    uvicorn main:app --reload  ← desde la terminal

Documentación interactiva disponible en:
    http://localhost:8000/docs        ← Swagger UI personalizado
    http://localhost:8000/redoc       ← ReDoc
    http://localhost:8000/openapi.json ← Schema JSON crudo
"""

import os
import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from utils.db import get_db_connection
from utils.docs_html import get_docs_html

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ── Aplicación FastAPI ────────────────────────────────────────────────────────

app = FastAPI(
    title="API La Hornilla",
    version="2.0.0",
    description=" ",   # espacio intencional — el panel se inyecta via JS
    docs_url=None,     # se reemplaza con endpoint custom /docs
    redoc_url="/redoc",
    openapi_tags=[
        {"name": "⚙️ Sistema",       "description": "Estado y monitoreo de la API"},
        {"name": "🗄️ Base de Datos", "description": "Verificación de conexión MySQL"},
    ],
)

# ── Archivos estáticos (logo, etc.) ──────────────────────────────────────────
_STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(_STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=_STATIC_DIR), name="static")

# ── CORS ──────────────────────────────────────────────────────────────────────
CORS_ORIGINS_FIJOS = [
    # Agregar dominios/IPs fijas cuando sea necesario:
    # "https://mi-frontend.com",
    # "http://192.168.10.100:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1|192\.168\.1\.\d+|192\.168\.10\.\d+)(:\d+)?",
    allow_origins=CORS_ORIGINS_FIJOS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
    expose_headers=["Content-Type", "Authorization"],
    max_age=3600,
)

# ── Middleware de seguridad ───────────────────────────────────────────────────

@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"]  = "nosniff"
    response.headers["X-Frame-Options"]         = "DENY"
    response.headers["X-XSS-Protection"]        = "1; mode=block"
    response.headers["Referrer-Policy"]         = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"]      = "geolocation=(), microphone=(), camera=(), payment=()"
    response.headers["Server"]                  = "LH-API"
    response.headers["X-Powered-By"]            = ""
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, private, max-age=0"
        response.headers["Pragma"]        = "no-cache"
        response.headers["Expires"]       = "0"
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.error(f"Error no manejado en {request.url.path}: {exc}")
    return JSONResponse(status_code=500, content={"error": "Error interno del servidor"})


# ── Routers ───────────────────────────────────────────────────────────────────
# Para registrar un nuevo módulo, añadir dos líneas:
#
#   from routers import mi_modulo
#   app.include_router(mi_modulo.router, prefix="/api/mi_modulo", tags=["Mi Modulo"])
#
# Ver routers/README.md para instrucciones detalladas.


# ── Endpoints de sistema (ocultos en Swagger, visibles en el panel de estado) ─

@app.get("/api/", tags=["⚙️ Sistema"], summary="Estado de la API")
def index():
    return {"message": "API La Hornilla activa", "version": "2.0.0"}


@app.get("/api/db/ping", tags=["🗄️ Base de Datos"], summary="Verificar conexión")
def ping_db():
    try:
        conn   = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()  # consumir resultado antes de cerrar
        cursor.close()
        conn.close()
        return {"status": "ok", "message": "Conexión exitosa"}
    except Exception:
        return JSONResponse(status_code=500, content={"status": "error", "message": "Sin conexión"})



# ── Documentación personalizada ───────────────────────────────────────────────

@app.get("/docs", include_in_schema=False)
def custom_docs():
    return HTMLResponse(content=get_docs_html())


# ── Inicio directo ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
