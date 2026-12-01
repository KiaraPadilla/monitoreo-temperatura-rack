import os

os.environ.setdefault("UMBRAL_C", "30")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("UMBRAL_C", "30")
    from servicio_iot.app.main import app
    return TestClient(app)


def _post(client, temp, **extra):
    return client.post("/lecturas", json={"equipo_id": "RACK-01", "temperatura_c": temp, **extra})


def test_p01_27_grados_guarda_sin_alerta(client):
    r = _post(client, 27.0).json()
    assert r["alerta"] is False and r["incidente_id"] is None
    assert len(client.get("/lecturas").json()) == 1


def test_30_grados_no_alerta(client):
    assert _post(client, 30.0).json()["alerta"] is False


def test_p02_31_2_abre_inc_001(client):
    r = _post(client, 31.2).json()
    assert r["alerta"] is True and r["incidente_id"] == "INC-001"
    inc = client.get("/incidentes/INC-001").json()
    assert inc["equipo_id"] == "RACK-01" and inc["temperatura_c"] == 31.2


def test_ids_con_formato_del_contrato(client):
    r = _post(client, 31.2).json()
    assert r["lectura_id"] == "LEC-001" and r["incidente_id"] == "INC-001"
    assert r["fecha"][-6:] == "-05:00"


def test_dos_alertas_seguidas_distinguen_incidentes(client):
    _post(client, 31.2)
    _post(client, 32.0)
    assert client.get("/incidentes/INC-002").json()["temperatura_c"] == 32.0


def test_lectura_repetida_no_duplica(client):
    _post(client, 31.2, lectura_id="LEC-005")
    _post(client, 31.2, lectura_id="LEC-005")
    assert len(client.get("/lecturas").json()) == 1


def test_incidente_inexistente(client):
    assert client.get("/incidentes/INC-999").json() == {"error": "INCIDENTE_NO_ENCONTRADO"}


def test_umbral_cambia_solo_desde_env(client, monkeypatch):
    monkeypatch.setenv("UMBRAL_C", "35")
    assert _post(client, 31.2).json()["alerta"] is False