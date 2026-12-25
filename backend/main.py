"""Ponto de entrada da API BiotecPredict."""

from fastapi import FastAPI

from backend.api.routes import batch, compliance, prediction
from backend.db.database import init_db

VERSION = "1.1.0"

init_db()

app = FastAPI(
    title="BiotecPredict",
    description="Plataforma de Manufatura Preditiva com Machine Learning",
    version=VERSION,
)

app.include_router(batch.router)
app.include_router(compliance.router)
app.include_router(prediction.router)


@app.get("/health", tags=["Health"])
def health_check():
    """Informa se a API está no ar."""
    return {"status": "ok", "service": "BiotecPredict", "version": VERSION}


@app.get("/", tags=["Root"])
def root():
    """Informa a versão e o endereço da documentação."""
    return {"message": "BiotecPredict API", "version": VERSION, "docs": "/docs", "redoc": "/redoc"}
