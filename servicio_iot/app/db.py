"""Persistencia SQLite (reemplaza las listas en memoria). Un incidente es una lectura con alerta."""
import os
import sqlite3
import threading
from contextlib import closing

_lock = threading.Lock()
_COLS = "lectura_id, equipo_id, temperatura_c, fecha, alerta, incidente_id"


def _con() -> sqlite3.Connection:
    con = sqlite3.connect(os.getenv("DB_PATH", "rack.db"))
    con.row_factory = sqlite3.Row
    con.execute(
        "CREATE TABLE IF NOT EXISTS lecturas (lectura_id TEXT PRIMARY KEY, equipo_id TEXT,"
        " temperatura_c REAL, fecha TEXT, alerta INTEGER, incidente_id TEXT)"
    )
    return con


def _dict(fila: sqlite3.Row) -> dict:
    d = dict(fila)
    d["alerta"] = bool(d["alerta"])
    return d


def guardar(equipo_id: str, temperatura_c: float, alerta: bool, fecha: str,
            lectura_id: str | None = None) -> dict:
    """Guarda la lectura. Si llega un lectura_id repetido, devuelve la ya guardada."""
    with _lock, closing(_con()) as c:
        if lectura_id:
            previa = c.execute(
                f"SELECT {_COLS} FROM lecturas WHERE lectura_id = ?", (lectura_id,)
            ).fetchone()
            if previa:
                return _dict(previa)
        n = c.execute("SELECT COUNT(*) FROM lecturas").fetchone()[0]
        lec_id = lectura_id or f"LEC-{n + 1:03d}"
        inc_id = None
        if alerta:
            m = c.execute(
                "SELECT COUNT(*) FROM lecturas WHERE incidente_id IS NOT NULL").fetchone()[0]
            inc_id = f"INC-{m + 1:03d}"
        c.execute("INSERT INTO lecturas VALUES (?, ?, ?, ?, ?, ?)",
                  (lec_id, equipo_id, temperatura_c, fecha, int(alerta), inc_id))
        c.commit()
        return {"lectura_id": lec_id, "equipo_id": equipo_id, "temperatura_c": temperatura_c,
                "fecha": fecha, "alerta": alerta, "incidente_id": inc_id}


def lecturas() -> list[dict]:
    with _lock, closing(_con()) as c:
        return [_dict(f) for f in c.execute(
            "SELECT " + _COLS + " FROM lecturas ORDER BY rowid")]


def incidente(incidente_id: str) -> dict | None:
    with _lock, closing(_con()) as c:
        f = c.execute("SELECT " + _COLS + " FROM lecturas WHERE incidente_id = ?",
                      (incidente_id,)).fetchone()
        return _dict(f) if f else None