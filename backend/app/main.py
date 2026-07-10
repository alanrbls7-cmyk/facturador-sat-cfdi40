"""FastAPI application entrypoint — CFDI 4.0 Facturador SAT."""
import os
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import settings
from .database import init_db

FRONTEND_DIR = Path(__file__).resolve().parent.parent.parent / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: ensure directories and DB schema exist."""
    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    settings.CSD_DIR.mkdir(parents=True, exist_ok=True)
    settings.GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    init_db()
    yield


app = FastAPI(
    title="Facturador SAT - CFDI 4.0",
    description="Aplicación local para facturación electrónica con CSF y PAC",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and register routers
from .routers import csf, invoices, clients, config_router  # noqa: E402

app.include_router(csf.router, prefix="/api", tags=["CSF"])
app.include_router(invoices.router, prefix="/api", tags=["Facturas"])
app.include_router(clients.router, prefix="/api", tags=["Clientes"])
app.include_router(config_router.router, prefix="/api", tags=["Configuración"])


@app.get("/api/health")
def health_check():
    """Simple health check endpoint."""
    return {"status": "ok", "version": "1.0.0"}


# Mount frontend static files — must be AFTER API routes
if FRONTEND_DIR.exists():
    # Mount CSS and JS directories
    css_dir = FRONTEND_DIR / "css"
    js_dir = FRONTEND_DIR / "js"
    if css_dir.exists():
        app.mount("/css", StaticFiles(directory=str(css_dir)), name="css")
    if js_dir.exists():
        app.mount("/js", StaticFiles(directory=str(js_dir)), name="js")
    # Serve index.html at root
    from fastapi.responses import FileResponse

    @app.get("/")
    async def serve_frontend():
        return FileResponse(str(FRONTEND_DIR / "index.html"))
