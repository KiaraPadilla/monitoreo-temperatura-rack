import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chatbot_ia"))
from tickets import registrar_ticket  # noqa: E402

FICHAS = Path(__file__).resolve().parent.parent / "data" / "ficha_rack_ejemplo.csv"
VALIDO = {"equipo_id": "RACK-01", "incidente_id": "INC-001", "temperatura_c": 31.2,
          "resumen": "RACK-01 reporta 31,2 grados.", "cola_atencion": "Soporte de infraestructura"}


def test_sin_aprobacion_no_crea_ticket(tmp_path):
    with pytest.raises(PermissionError):
        registrar_ticket(VALIDO, "", tmp_path / "t.csv", tmp_path / "e.csv", FICHAS)
    assert not (tmp_path / "t.csv").exists()


def test_con_aprobacion_crea_ticket(tmp_path):
    r = registrar_ticket(VALIDO, "encargado", tmp_path / "t.csv", tmp_path / "e.csv", FICHAS)
    assert r["estado"] == "CREADO" and r["ticket_id"] == "TCK-001"
    assert (tmp_path / "t.csv").read_text(encoding="utf-8").count("\n") == 1


def test_equipo_sin_ficha_va_a_revision(tmp_path):
    r = registrar_ticket({**VALIDO, "equipo_id": "RACK-99"}, "encargado",
                         tmp_path / "t.csv", tmp_path / "e.csv", FICHAS)
    assert r["estado"] == "REVISION"
    assert not (tmp_path / "t.csv").exists()
    assert (tmp_path / "e.csv").exists()
