"""Fichas con el formato de la salida del bot de RPA (rpa/salida/ficha_rack.csv)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chatbot_ia"))
from tickets import registrar_ticket, motivo_ficha  # noqa: E402

CSV_RPA = (
    "equipo_id,ubicacion,cola_atencion,estado_consulta\n"
    "RACK-01,LAB-02,Soporte de infraestructura,OK\n"
    "RACK-02,LAB-03,,FICHA_INCOMPLETA\n"
    "RACK-99,,,FICHA_NO_ENCONTRADA\n"
)


def _payload(equipo):
    return {"equipo_id": equipo, "incidente_id": "INC-001", "temperatura_c": 31.2,
            "resumen": f"{equipo} reporta 31,2 grados.", "cola_atencion": "Soporte de infraestructura"}


def _fichas(tmp_path):
    ruta = tmp_path / "ficha_rack.csv"
    ruta.write_text(CSV_RPA, encoding="utf-8")
    return ruta


def test_motivo_ficha():
    assert motivo_ficha(None) == "FICHA_NO_ENCONTRADA"
    assert motivo_ficha({"cola_atencion": "Soporte", "estado_consulta": "OK"}) is None
    assert motivo_ficha({"cola_atencion": "Soporte"}) is None          # CSV de ejemplo, sin estado
    assert motivo_ficha({"cola_atencion": "", "estado_consulta": "FICHA_INCOMPLETA"}) == "FICHA_INCOMPLETA"
    assert motivo_ficha({"cola_atencion": "", "estado_consulta": "FICHA_NO_ENCONTRADA"}) == "FICHA_NO_ENCONTRADA"


def test_rack01_con_ficha_ok_crea_ticket(tmp_path):
    r = registrar_ticket(_payload("RACK-01"), "encargado", tmp_path / "t.csv", tmp_path / "e.csv", _fichas(tmp_path))
    assert r["estado"] == "CREADO"


def test_rack02_ficha_incompleta_va_a_revision(tmp_path):
    r = registrar_ticket(_payload("RACK-02"), "encargado", tmp_path / "t.csv", tmp_path / "e.csv", _fichas(tmp_path))
    assert r["estado"] == "REVISION" and r["motivo"] == "FICHA_INCOMPLETA"
    assert not (tmp_path / "t.csv").exists()
    assert "FICHA_INCOMPLETA" in (tmp_path / "e.csv").read_text(encoding="utf-8")


def test_rack99_no_encontrado_va_a_revision(tmp_path):
    r = registrar_ticket(_payload("RACK-99"), "encargado", tmp_path / "t.csv", tmp_path / "e.csv", _fichas(tmp_path))
    assert r["estado"] == "REVISION" and r["motivo"] == "FICHA_NO_ENCONTRADA"
    assert not (tmp_path / "t.csv").exists()
