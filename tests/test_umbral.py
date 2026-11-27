import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "servicio_iot"))

from app.reglas import supera_umbral  # noqa: E402


def test_27_no_alerta():
    assert supera_umbral(27.0) is False


def test_30_no_alerta():
    assert supera_umbral(30.0) is False


def test_31_2_alerta():
    assert supera_umbral(31.2) is True
