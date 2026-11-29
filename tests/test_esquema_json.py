import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chatbot_ia"))
from esquema_ticket import TicketPayload  # noqa: E402

VALIDO = {"equipo_id": "RACK-01", "incidente_id": "INC-001", "temperatura_c": 31.2,
          "resumen": "RACK-01 reporta 31,2 grados.", "cola_atencion": "Soporte de infraestructura"}


def test_json_valido():
    assert TicketPayload(**VALIDO).temperatura_c == 31.2


def test_equipo_con_formato_incorrecto():
    with pytest.raises(ValidationError):
        TicketPayload(**{**VALIDO, "equipo_id": "rack1"})


def test_campo_extra_prohibido():
    with pytest.raises(ValidationError):
        TicketPayload(**{**VALIDO, "extra": "x"})


def test_temperatura_no_numerica():
    with pytest.raises(ValidationError):
        TicketPayload(**{**VALIDO, "temperatura_c": "alta"})
