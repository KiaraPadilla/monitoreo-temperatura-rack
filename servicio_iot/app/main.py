from datetime import datetime, timezone, timedelta

from fastapi import FastAPI
from pydantic import BaseModel

from .reglas import supera_umbral

app = FastAPI(title="Servicio IoT - Monitoreo de racks")

LECTURAS: list[dict] = []   # TODO (A): reemplazar por SQLite
INCIDENTES: dict[str, dict] = {}
LIMA = timezone(timedelta(hours=-5))


class Lectura(BaseModel):
    equipo_id: str
    temperatura_c: float


@app.post("/lecturas")
def recibir_lectura(lectura: Lectura):
    lec_id = f"LEC-{len(LECTURAS) + 1:03d}"
    alerta = supera_umbral(lectura.temperatura_c)
    registro = {
        "lectura_id": lec_id,
        "equipo_id": lectura.equipo_id,
        "temperatura_c": lectura.temperatura_c,
        "fecha": datetime.now(LIMA).isoformat(),
        "alerta": alerta,
        "incidente_id": None,
    }
    if alerta:
        inc_id = f"INC-{len(INCIDENTES) + 1:03d}"
        registro["incidente_id"] = inc_id
        INCIDENTES[inc_id] = registro
    LECTURAS.append(registro)
    return registro


@app.get("/lecturas")
def listar_lecturas():
    return LECTURAS


@app.get("/incidentes/{incidente_id}")
def obtener_incidente(incidente_id: str):
    return INCIDENTES.get(incidente_id, {"error": "INCIDENTE_NO_ENCONTRADO"})
