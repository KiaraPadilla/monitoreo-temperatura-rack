import csv
import datetime
import os
from pathlib import Path

from esquema_ticket import TicketPayload

RAIZ = Path(__file__).resolve().parent.parent
RUTA_TICKETS = Path(os.getenv("TICKETS_CSV", RAIZ / "data" / "tickets.csv"))
RUTA_EXCEPCIONES = Path(os.getenv("EXCEPCIONES_CSV", RAIZ / "data" / "excepciones.csv"))
# Cuando C tenga su salida real, apuntar FICHA_CSV a rpa/salida/ficha_rack.csv
RUTA_FICHAS = Path(os.getenv("FICHA_CSV", RAIZ / "data" / "ficha_rack_ejemplo.csv"))


def _ahora() -> str:
    return datetime.datetime.now().astimezone().isoformat()


def _siguiente(ruta: Path) -> int:
    if not ruta.exists():
        return 1
    with open(ruta, encoding="utf-8") as f:
        return sum(1 for _ in f) + 1


def _agregar(ruta: Path, fila: list) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(fila)


def buscar_ficha(equipo_id: str, ruta: Path = None):
    """Devuelve la ficha del equipo o None. Nunca usa la ficha de otro equipo."""
    ruta = ruta or RUTA_FICHAS
    if not ruta.exists():
        return None
    with open(ruta, encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            if fila.get("equipo_id") == equipo_id:
                return fila
    return None


def motivo_ficha(ficha):
    """None si la ficha sirve; si no, el codigo de excepcion del contrato.

    Entiende la salida del bot de RPA (columna estado_consulta) y tambien
    el CSV de ejemplo, que no tiene esa columna.
    """
    if ficha is None:
        return "FICHA_NO_ENCONTRADA"
    estado = (ficha.get("estado_consulta") or "OK").strip()
    if estado == "FICHA_NO_ENCONTRADA":
        return "FICHA_NO_ENCONTRADA"
    if estado == "FICHA_INCOMPLETA" or not (ficha.get("cola_atencion") or "").strip():
        return "FICHA_INCOMPLETA"
    return None


def registrar_ticket(payload: dict, aprobado_por: str,
                     ruta_tickets: Path = None, ruta_excepciones: Path = None,
                     ruta_fichas: Path = None) -> dict:
    ruta_tickets = ruta_tickets or RUTA_TICKETS
    ruta_excepciones = ruta_excepciones or RUTA_EXCEPCIONES

    if not aprobado_por or not aprobado_por.strip():
        raise PermissionError("Falta la aprobacion humana")

    datos = TicketPayload(**payload)  # valida; lanza ValidationError si falla

    ficha = buscar_ficha(datos.equipo_id, ruta_fichas)
    motivo = motivo_ficha(ficha)
    if motivo:
        _agregar(ruta_excepciones, [datos.incidente_id, datos.equipo_id,
                                    motivo, _ahora()])
        return {"ticket_id": None, "incidente_id": datos.incidente_id,
                "estado": "REVISION", "motivo": motivo,
                "fecha": _ahora()}

    ticket_id = f"TCK-{_siguiente(ruta_tickets):03d}"
    fecha = _ahora()
    _agregar(ruta_tickets, [ticket_id, datos.incidente_id, datos.equipo_id,
                            datos.temperatura_c, ficha["cola_atencion"],
                            aprobado_por.strip(), fecha])
    return {"ticket_id": ticket_id, "incidente_id": datos.incidente_id,
            "estado": "CREADO", "fecha": fecha}
    
def _ahora() -> str:
    lima = datetime.timezone(datetime.timedelta(hours=-5))
    return datetime.datetime.now(lima).isoformat()
