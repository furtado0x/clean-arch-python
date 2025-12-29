from contextlib import asynccontextmanager

from fastapi import FastAPI

from nubank_startup.adapters.fastapi.models.base import create_tables
from nubank_startup.adapters.fastapi.routes.conta_routes import router as conta_router
from nubank_startup.adapters.fastapi.routes.pix_routes import router as pix_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerencia o ciclo de vida da aplicação."""
    # Startup
    create_tables()
    yield
    # Shutdown (se necessário)


app = FastAPI(
    title="NuBank Clone API",
    description="API de exemplo usando Clean Architecture com FastAPI",
    version="1.0.0",
    lifespan=lifespan,
)

# Inclui rotas
app.include_router(conta_router, prefix="/api/v1")
app.include_router(pix_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
