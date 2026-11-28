import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from . import db
from .reglas import supera_umbral

app = FastAPI(title="Servicio IoT - Monitoreo de racks")

LIMA = timezone(timedelta(hours=-5))
STATIC = Path(__file__).parent.parent / "tablero"


class Lectura(BaseModel):
    equipo_id: str = Field(min_length=1, max_length=40)
    temperatura_c: float = Field(ge=-50, le=150)
    lectura_id: str | None = None   # opcional: el simulador manda LEC-001..005
    fecha: str | None = None        # opcional, ISO 8601 con zona horaria


@app.get("/")
def tablero():
    return FileResponse(STATIC / "index.html")


@app.get("/health")
def health():
    umbral = os.getenv("UMBRAL_C")
    return {"status": "ok", "umbral_c": float(umbral) if umbral else None}


@app.post("/lecturas")
def recibir_lectura(lectura: Lectura):
    return db.guardar(
        lectura.equipo_id,
        lectura.temperatura_c,
        supera_umbral(lectura.temperatura_c),
        lectura.fecha or datetime.now(LIMA).isoformat(timespec="seconds"),
        lectura.lectura_id,
    )


@app.get("/lecturas")
def listar_lecturas():
    return db.lecturas()


@app.get("/incidentes/{incidente_id}")
def obtener_incidente(incidente_id: str):
    return db.incidente(incidente_id) or {"error": "INCIDENTE_NO_ENCONTRADO"}