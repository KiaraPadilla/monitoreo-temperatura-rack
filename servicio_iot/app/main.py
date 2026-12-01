import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, ValidationError

from . import db, integracion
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


class TicketIn(BaseModel):
    payload: dict               # JSON de la IA (ver CONTRATO.md)
    aprobado_por: str = ""      # sin aprobacion humana no se crea el ticket


@app.post("/tickets")
def crear_ticket(entrada: TicketIn):
    if not entrada.aprobado_por.strip():
        raise HTTPException(403, {"error": "APROBACION_REQUERIDA"})
    try:
        registrar_ticket, TicketPayload = integracion.cargar()
    except ImportError:
        raise HTTPException(503, {"error": "MODULO_TICKETS_NO_DISPONIBLE"})
    try:
        datos = TicketPayload(**entrada.payload)
    except ValidationError as e:
        raise HTTPException(422, json.loads(e.json(include_url=False)))
    incidente = db.incidente(datos.incidente_id)
    if incidente is None:
        raise HTTPException(404, {"error": "INCIDENTE_NO_ENCONTRADO"})
    if incidente["equipo_id"] != datos.equipo_id:
        raise HTTPException(409, {"error": "EQUIPO_NO_COINCIDE"})
    return registrar_ticket(entrada.payload, entrada.aprobado_por)
